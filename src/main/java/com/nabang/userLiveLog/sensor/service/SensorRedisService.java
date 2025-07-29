package com.nabang.userLiveLog.sensor.service;

import com.fasterxml.jackson.databind.JsonNode;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.data.redis.core.StringRedisTemplate;
import org.springframework.stereotype.Service;

import java.time.Instant;
import java.util.HashMap;
import java.util.Map;

@Slf4j
@RequiredArgsConstructor
@Service
public class SensorRedisService {

    private final StringRedisTemplate redisTemplate;

    public void saveSensorReadingToRedis(String deviceId, JsonNode data) {
        String key = "device:" + deviceId;
        JsonNode sensor = data.path("sensor");

        Map<String, String> values = new HashMap<>();
        values.put("tmp", String.valueOf(sensor.path("value").asDouble()));
        values.put("humidity", String.valueOf(sensor.path("humidity").asDouble()));
        values.put("illuminance", String.valueOf(sensor.path("illuminance").asDouble()));

        long timestamp = data.path("timestamp").asLong(System.currentTimeMillis());
        values.put("updatedAt", Instant.ofEpochMilli(timestamp).toString());

        redisTemplate.opsForHash().putAll(key, values);
        log.info("[Redis 저장 완료] {}", key);
    }
}
