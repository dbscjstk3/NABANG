package com.nabang.mqtt.service;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.messaging.Message;
import org.springframework.messaging.MessageChannel;
import org.springframework.messaging.support.MessageBuilder;
import org.springframework.stereotype.Service;

@Slf4j
@Service
@RequiredArgsConstructor
public class MqttPublishService {

    private final MessageChannel mqttOutboundChannel;
    private final ObjectMapper objectMapper;

    /**
     * 텍스트 메시지 발송
     */
    public void publish(String topic, String message) {
        try {
            Message<String> mqttMessage =
                    MessageBuilder.withPayload(message)
                            .setHeader("mqtt_topic", topic)
                            .setHeader("mqtt_qos", 1)
                            .setHeader("mqtt_retained", false)
                            .build();

            mqttOutboundChannel.send(mqttMessage);
            log.info("MQTT 메시지 발송 완료 - topic {}, message: {}", topic, message);
        } catch (Exception e) {
            log.error("MQTT 메시지 발송 실패 - topic: {}, error: {}", topic, e.getMessage(), e);
        }
    }

    /**
     * JSON 객체 발송
     */
    public void publishJson(String topic, Object data) {
        try {
            String jsonMessage = objectMapper.writeValueAsString(data);
            publish(topic, jsonMessage);
        } catch (Exception e) {
            log.error("[ERROR] JSON 메시지 발송 실패 - topic: {}, error: {}", topic, e.getMessage(), e);
        }
    }
}
