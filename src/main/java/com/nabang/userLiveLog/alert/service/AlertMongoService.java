package com.nabang.userLiveLog.alert.service;

import com.fasterxml.jackson.databind.JsonNode;
import com.nabang.userLiveLog.alert.entity.Alert;
import com.nabang.userLiveLog.alert.repository.AlertRepository;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.data.redis.core.RedisTemplate;
import org.springframework.messaging.simp.SimpMessagingTemplate;
import org.springframework.stereotype.Service;

import java.time.Instant;
import java.util.Optional;


@Slf4j
@RequiredArgsConstructor
@Service
public class AlertMongoService {

    private final AlertRepository alertRepository;

    public Alert saveAlertToMongo(JsonNode alertData) {
        Alert alert = Alert.builder()
                .deviceId(alertData.path("deviceId").asLong())
                .alertType(alertData.path("alertType").asText())
                .message(alertData.path("message").asText())
                .concentration(alertData.path("concentration").asDouble())
                .timestamp(Instant.now())
                .build();

        // 유저 아이디 등록 필요

        Alert savedAlert = alertRepository.save(alert);
        log.info("[Alert MongoDB 저장] deviceId: {}, type: {}", savedAlert.getDeviceId(), savedAlert.getAlertType());

        return savedAlert;
    }

}
