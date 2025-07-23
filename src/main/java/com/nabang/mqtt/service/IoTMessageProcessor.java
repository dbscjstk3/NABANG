package com.nabang.mqtt.service;

import com.fasterxml.jackson.core.JsonParser;
import com.fasterxml.jackson.core.JsonProcessingException;
import com.fasterxml.jackson.databind.DeserializationFeature;
import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.integration.annotation.ServiceActivator;
import org.springframework.messaging.Message;
import org.springframework.stereotype.Service;

@Slf4j
@Service
@RequiredArgsConstructor
public class IoTMessageProcessor {

    private final ObjectMapper objectMapper;

    public IoTMessageProcessor() {
        this.objectMapper = new ObjectMapper();
        this.objectMapper.configure(DeserializationFeature.FAIL_ON_UNKNOWN_PROPERTIES, false);
        this.objectMapper.configure(JsonParser.Feature.ALLOW_COMMENTS, true);
    }

    @ServiceActivator(inputChannel = "mqttInputChannel")
    public void processMessage(Message<String> message) {
        try {
            String topic = (String) message.getHeaders().get("mqtt_receivedTopic");
            String payload = message.getPayload();
            Integer qos = (Integer) message.getHeaders().get("mqtt_receivedQos");

            log.info("MQTT 메시지 수신 - Topic: {}, QoS: {}", topic, qos);
            log.debug("Payload: {}", payload);

            if(isJsonMessage(payload)) {
                processJsonMessage(topic, payload);
                return;
            }
            processPlainMessage(topic, payload);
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

            if(topic.contains("sensor")) {
                handleSensorData(topic, rootNode);
                return;
            }
            if(topic.contains("device")) {
                handleDeviceData(topic, rootNode);
                return;
            }
            if(topic.contains("alter")) {
                handleAlertData(topic, rootNode);
                return;
            }
            handleGenericData(topic, rootNode);

        } catch (JsonProcessingException e) {
            log.error("[ERROR]JSON 파싱 실패 - topic: {}, payload: {}", topic, payload);
            log.debug(e.getMessage(), e);
        }
    }

    private void handleSensorData(String topic, JsonNode data) {
        String sensorId = data.get("sensorId").asText("unknown");
        String sensorType = extractSensorType(topic);

        if("tmp".equals(sensorType)) {
            double temperature = data.path("value").asDouble();
            long timestamp = data.path("timestamp").asLong(System.currentTimeMillis());

            log.info("tmp data - ID: {}, temperature: {}, timestamp: {}",sensorId, temperature, timestamp);

            // 임계값
            if(temperature > 30 || temperature < -30) {
                log.warn("temperature alerted - sensor: {}, tmp: {}", sensorId, temperature);
            }
        }
    }

    private void handleDeviceData(String topic, JsonNode data) {
        String deviceId = data.get("deviceId").asText("unknown");
        String status = data.get("status").asText("unknown");

        log.info("deviceId: {}, status: {}", deviceId, status);

        if ("offline".equals(status)) {
            log.warn("device is off - {}", deviceId);
        }
    }

    private void handleAlertData(String topic, JsonNode data) {
        String alertType = data.path("type").asText("general");
        String message = data.path("message").asText("");
        String severity = data.path("severity").asText("info");

        log.warn("alert received - alertType: {}, message: {}, severity: {}", alertType, message, severity);

        if ("critical".equals(severity)) {
            log.error("emergency: {}", message);
        }
    }

    private void handleGenericData(String topic, JsonNode data) {
        log.info("Generic message - topic: {}, data: {}", topic, data.toString());
    }

    private void processPlainMessage(String topic, String payload) {
        log.info("Plain message - topic: {}, payload: {}", topic, payload);
    }

    private String extractSensorType(String topic) {
        String[] parts = topic.split("/");
        return parts.length > 2 ? parts[2] : "unknown"; // "sensor/temp001/tmp" -> tmp
    }
}
