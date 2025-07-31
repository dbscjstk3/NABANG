package com.nabang.userLiveLog.sensor.scheduler;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.nabang.userLiveLog.sensor.service.SensorMongoService;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.data.redis.core.RedisTemplate;
import org.springframework.scheduling.annotation.Scheduled;
import org.springframework.stereotype.Service;

import java.time.Instant;
import java.time.temporal.ChronoUnit;
import java.util.Set;

@Service
@RequiredArgsConstructor
@Slf4j
public class SensorDataScheduler {

    private final RedisTemplate<String, Object> redisTemplate;
    private final SensorMongoService sensorMongoService;
    private final ObjectMapper objectMapper;

    @Scheduled(fixedRate = 300000) // 5분마다 실행
    public void transferSensorDataToMongoDB() {
        log.info("[센서 데이터 이관 시작] Redis → MongoDB");

        try {
            long sixMinutesAgo = Instant.now().minus(6, ChronoUnit.MINUTES).toEpochMilli();

            String pattern = "sensor:*";
            Set<String> keys = redisTemplate.keys(pattern);

            if (keys == null || keys.isEmpty()) {
                log.info("[센서 데이터 이관] 이관할 데이터가 없습니다.");
                return;
            }

            int transferCount = 0;

            for (String key : keys) {
                try {
                    String[] parts = key.split(":");
                    if (parts.length >= 3) {
                        long timestamp = Long.parseLong(parts[2]);

                        if (timestamp <= sixMinutesAgo) {
                            String sensorDataJson = (String) redisTemplate.opsForValue().get(key);

                            if (sensorDataJson != null) {
                                JsonNode data = objectMapper.readTree(sensorDataJson);
                                sensorMongoService.saveSensorReadingToMongo(data);

                                redisTemplate.delete(key);
                                transferCount++;
                            }
                        }
                    }
                } catch (Exception e) {
                    log.error("[센서 데이터 이관 오류] Key: {}, Error: {}", key, e.getMessage());
                }
            }

            log.info("[센서 데이터 이관 완료] {}개 데이터 이관", transferCount);

        } catch (Exception e) {
            log.error("[센서 데이터 이관 오류] {}", e.getMessage(), e);
        }
    }
}
