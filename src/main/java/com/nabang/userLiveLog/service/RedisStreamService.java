package com.nabang.userLiveLog.service;

import com.fasterxml.jackson.databind.JsonNode;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;

import org.springframework.data.redis.core.RedisTemplate;
import org.springframework.stereotype.Service;

import java.time.Duration;
import java.util.Map;

@Slf4j
@RequiredArgsConstructor
@Service
public class RedisStreamService {

    private final RedisTemplate<String, Object> redisTemplate;

    public void publishSensorData(JsonNode data) {
        Map<String, Object> streamData = Map.of(
                "deviceId", data.path("deviceId").asInt(),
                "concentration", data.path("concentration").asDouble(),
                "timestamp", data.path("timestamp").asLong(),
                "sensor", data.path("sensor").toString()
        );

        redisTemplate.opsForStream().add("sensor-stream", streamData);
        log.info("[Redis Stream 발행] sensor-stream");
    }

    public void publishAlertData(JsonNode data) {
        Map<String, Object> streamData = Map.of(
                "deviceId", data.path("deviceId").asInt(),
                "alertType", data.path("alertType").asDouble(),
                "concentration", data.path("concentration").asDouble(),
                "timestamp", data.path("timestamp").asLong(),
                "userId", data.path("userId").toString()
        );
        
        redisTemplate.opsForStream().add("alert-stream", streamData);
        log.info("[Redis Stream 발행] alert-stream");
    }
    
    public void cacheSensorData(JsonNode data) {
        int deviceId = data.path("deviceId").asInt();
        long timestamp = data.path("timestamp").asLong();

        String redisKey = String.format("sensor:%d:%d", deviceId, timestamp);

        redisTemplate.opsForValue().set(redisKey, data.toString(), Duration.ofMinutes(7));

        log.info("[Redis Cache 저장] Key: {}", redisKey);
    }
}
