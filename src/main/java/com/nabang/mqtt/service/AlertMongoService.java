package com.nabang.mqtt.service;

import com.fasterxml.jackson.annotation.JsonAlias;
import com.fasterxml.jackson.databind.JsonNode;
import com.nabang.mqtt.entity.Alert;
import com.nabang.mqtt.repository.AlertRepository;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.context.annotation.Bean;
import org.springframework.data.redis.core.RedisTemplate;
import org.springframework.messaging.simp.SimpMessagingTemplate;
import org.springframework.stereotype.Service;

import java.time.Instant;
import java.util.Optional;


@Slf4j
@RequiredArgsConstructor
@Service
public class AlertMongoService {

    private AlertRepository alertRepository;
    private final RedisTemplate<String, Object> redisTemplate;
    private final Optional<SimpMessagingTemplate> messagingTemplate; //WebSocket 설정 필요

    public Alert saveAlertToMongo(JsonNode alertData) {
        Alert alert = Alert.builder()
                .deviceId(alertData.path("deviceId").asInt())
                .alertType(alertData.path("alertType").asText())
                .message(alertData.path("message").asText())
                .concentration(alertData.path("concentration").asDouble())
                .timestamp(Instant.now())
                .build();

        Alert savedAlert = alertRepository.save(alert);
        log.info("[Alert MongoDB 저장] deviceId: {}, type: {}", savedAlert.getDeviceId(), savedAlert.getAlertType());

        return savedAlert;
    }

}
