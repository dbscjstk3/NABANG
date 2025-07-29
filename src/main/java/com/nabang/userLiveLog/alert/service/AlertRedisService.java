package com.nabang.userLiveLog.alert.service;

import com.nabang.userLiveLog.alert.entity.Alert;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.data.redis.core.RedisTemplate;
import org.springframework.stereotype.Service;

import java.time.Duration;
import java.util.List;

@Slf4j
@RequiredArgsConstructor
@Service
public class AlertRedisService {

    private final RedisTemplate<String, Object> redisTemplate;

    public void cacheLatestAlert(Alert alert){
        String redisKey = "alert:latest" + alert.getDeviceId();
        redisTemplate.opsForValue().set(redisKey, alert, Duration.ofHours(1));

        log.info("[Alert Redis Cache] deviceId: {}", alert.getDeviceId());
    }

    public void cacheUserAlerts(String userId, Alert alert){
        String redisKey = "alert:user" + userId;

        // 사용자별 최근 알림 리스트에 추가
        redisTemplate.opsForList().leftPush(redisKey, alert);
        redisTemplate.opsForList().trim(redisKey, 0, 49);
        redisTemplate.expire(redisKey, Duration.ofHours(1));

        log.info("[User Alert Cache] userId:{}, deviceId: {}", userId, alert.getDeviceId());
    }

    public Alert getLatestAlert(String deviceId){
        String redisKey = "alert:latest" + deviceId;
        return (Alert) redisTemplate.opsForValue().get(redisKey);
    }

    // 최근 10개의 유저 캐시를 리스트로 반환
    public List<Object> getUserRecentAlerts(String userId) {
        String redisKey = "alert:user" + userId;
        return redisTemplate.opsForList().range(redisKey, 0, 10);
    }
}
