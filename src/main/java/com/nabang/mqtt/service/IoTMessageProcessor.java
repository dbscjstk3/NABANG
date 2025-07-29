package com.nabang.mqtt.service;

import com.fasterxml.jackson.core.JsonProcessingException;
import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.nabang.mqtt.alert.entity.Alert;
import com.nabang.mqtt.alert.service.AlertMongoService;
import com.nabang.mqtt.alert.service.AlertRedisService;
import com.nabang.mqtt.alert.service.AlertStatsService;
import com.nabang.mqtt.sensor.service.SensorMongoService;
import com.nabang.mqtt.sensor.service.SensorRedisService;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.integration.annotation.ServiceActivator;

import org.springframework.messaging.Message;
import org.springframework.messaging.simp.SimpMessagingTemplate;
import org.springframework.stereotype.Service;

import java.util.Optional;
import java.util.concurrent.CompletableFuture;

@Slf4j
@Service
@RequiredArgsConstructor
public class IoTMessageProcessor {

    private final ObjectMapper objectMapper;
    private final SensorRedisService sensorRedisService;

    private final AlertMongoService alertMongoService;
    private final AlertRedisService alertRedisService;


    private final RedisStreamService redisStreamService;
    private final Optional<SimpMessagingTemplate> messagingTemplate;
    private final AlertStatsService alertStatsService;


    @ServiceActivator(inputChannel = "mqttInputChannel")
    public void processMessage(Message<String> message) {
        try {
            String topic = (String) message.getHeaders().get("mqtt_receivedTopic");
            String payload = message.getPayload();

            log.info("MQTT 메시지 수신 - Topic: {}, payload: {}", topic, payload);

            if(isJsonMessage(payload)) {
                processJsonMessage(topic, payload);
            } else {
                processPlainMessage(topic, payload);
            }

        } catch (Exception e) {
            log.error("메시지 처리 실패: {}", e.getMessage(), e);
        }
    }

    private boolean isJsonMessage(String payload) {
        return payload.trim().startsWith("{") || payload.trim().startsWith("[");
    }

    private void processJsonMessage(String topic, String payload) {
        try {
            JsonNode rootNode = objectMapper.readTree(payload);

            if(topic.contains("sensor") && topic.contains("data")) {
                handleSensorData(topic, rootNode);
                return;
            }
            if(topic.contains("alert")) {
                handleAlertData(topic, rootNode);
                return;
            }
            if(topic.contains("device")) {
                handleDeviceData(topic, rootNode);
                return;
            }
            handleGenericData(topic, rootNode);

        } catch (JsonProcessingException e) {
            log.error("[ERROR]JSON 파싱 실패 - topic: {}, payload: {}", topic, payload);
            log.debug(e.getMessage(), e);
        }
    }

    /**
     * 센서 데이터 처리: 병렬 처리 사용
     * @param topic
     * @param data
     */
    private void handleSensorData(String topic, JsonNode data) {
        long deviceId = data.path("device_id").asLong(-1);
        double concentration = data.path("concentration").asDouble(0.0);

        JsonNode sensorNode = data.path("sensor");
        double temperature = sensorNode.path("tmp").asDouble(0.0);
        double humidity = sensorNode.path("humidity").asDouble(0.0);
        double illuminance = sensorNode.path("illuminance").asDouble(0.0);

        log.info("센서 데이터 처리 - deviceId: {}, temp: {}°C, humidity: {}%, illuminance: {}, concentration: {}",
                deviceId, temperature, humidity, illuminance, concentration);

        // 유효값 검증
        validateSensorThresholds(deviceId, temperature, concentration);

        // 병렬 처리: Redis Stream + Redis Cache
        CompletableFuture.allOf(
                // Redis Stream 발행으로 실시간 처리
                CompletableFuture.runAsync(() -> redisStreamService.publishSensorData(data)),

                // Redis Cache 저장(7분)
                CompletableFuture.runAsync(() -> {
                    String deviceIdStr = String.valueOf(deviceId);
                    sensorRedisService.saveSensorReadingToRedis(deviceIdStr, data);
                    redisStreamService.cacheSensorData(data);
                })
        ).exceptionally(throwable -> {
            log.error("[Sensor Data 오류] deviceId: {}, error: {}", deviceId, throwable.getMessage());
            return null;
        });

        log.info("[Sensor Data 처리 완료] deviceId: {}", deviceId);
    }

    /**
     * Alert 데이터 처리
     * @param topic
     * @param data
     */
    private void handleAlertData(String topic, JsonNode data) {
        String alertType = data.path("type").asText("general");
        String message = data.path("message").asText("");
        int deviceId = data.path("device_id").asInt(-1);

        log.warn("[Alert 수신] deviceId:{} , type: {}, message: {}", deviceId, alertType, message);

        // WebSocket 실시간 전송
        messagingTemplate.ifPresent(template -> {
            template.convertAndSend("/topic/alerts/" , data.toString());
            template.convertAndSend("/topic/alerts/broadcast", data.toString());
            log.info("[실시간 알림 전송] deviceId: {}", deviceId);
        });

        // 병렬 처리
        CompletableFuture.allOf(
                CompletableFuture.supplyAsync(() ->
                        alertMongoService.saveAlertToMongo(data))
                        .thenAccept(savedAlert -> processAlterPostSave(savedAlert))

        );
    }

    /**
     * MongoDB 저장 후 후속 처리
     * @param savedAlert
     */
    private void processAlterPostSave(Alert savedAlert) {
        CompletableFuture.allOf(
                // Redis Cache 저장
                CompletableFuture.runAsync(() -> {
                    alertRedisService.cacheLatestAlert((savedAlert));
                    if (savedAlert.getUserId() != null && !savedAlert.getUserId().isEmpty()) {
                        alertRedisService.cacheUserAlerts(savedAlert.getUserId(), savedAlert);
                    }
                }),

                // 통계 및 랭킹 업데이트
                CompletableFuture.runAsync(() -> {
                    alertStatsService.updateRealTimeStats(savedAlert);
                    alertStatsService.updateRankingData(savedAlert);
                })

        ).exceptionally(throwable -> {
            log.error("[Alert 후속 처리 오류] {}", throwable.getMessage());
            return null;
        });
    }

    /**
     * Device 상태 처리
     * @param topic
     * @param data
     */
    private void handleDeviceData(String topic, JsonNode data) {
        String deviceId = data.get("deviceId").asText("unknown");
        String status = data.get("status").asText("unknown");

        log.info("deviceId: {}, status: {}", deviceId, status);

        if ("offline".equals(status)) {
            log.warn("디바이스 오프라인 - {}", deviceId);
        }
    }

    private void handleGenericData(String topic, JsonNode data) {
        log.info("일반 메시지 - topic: {}, data: {}", topic, data.toString());
    }

    private void processPlainMessage(String topic, String payload) {
        log.info("텍스트 메시지 - topic: {}, payload: {}", topic, payload);
    }

    /**
     * 임계값 초과 시 Alert 생성
     * @param deviceId
     * @param temperature
     * @param concentration
     */
    private void validateSensorThresholds(long deviceId, double temperature, double concentration) {
        if(temperature > 40 || temperature < -20) {
            log.warn("온도 임계값 초과 - device: {}, temperature: {}°C", deviceId, temperature);

            JsonNode tempAlert = createTemperatureAlert(deviceId, temperature);
            handleAlertData("alert/sensor/tmp", tempAlert);
        }

        if(concentration > 1.0) {
            log.warn("집중 임계값 초과 - device: {}, concentration: {}", deviceId, concentration);

            JsonNode concentrationAlert = createConcentrationAlert(deviceId, concentration);
            handleAlertData("alert/sensor/concentration", concentrationAlert);
        }
    }

    private JsonNode createTemperatureAlert(long deviceId, double temperature) {
        return objectMapper.createObjectNode()
                .put("deviceId", deviceId)
                .put("alertType", "TEMPERATURE_THRESHOLD")
                .put("message", String.format("온도 임계값 초과: %.1f°C", temperature))
                .put("timestamp", System.currentTimeMillis());
    }

    private JsonNode createConcentrationAlert(long deviceId, double concentration) {
        return objectMapper.createObjectNode()
                .put("deviceId", deviceId)
                .put("alertType", "CONCENTRATION_THRESHOLD")
                .put("messaage", String.format("집중도 임계값 초과: %.2f", concentration))
                .put("timestamp", System.currentTimeMillis());
    }
}
