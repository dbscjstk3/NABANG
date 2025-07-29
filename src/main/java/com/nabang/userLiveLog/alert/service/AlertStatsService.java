package com.nabang.userLiveLog.alert.service;

import com.nabang.userLiveLog.alert.entity.Alert;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.data.redis.core.RedisTemplate;
import org.springframework.stereotype.Service;

import java.time.Duration;
import java.time.Instant;

@Service
@RequiredArgsConstructor
@Slf4j
public class AlertStatsService {

    private final RedisTemplate<String, Object> redisTemplate;

    public void updateRealTimeStats(Alert alert) {
        // 디바이스별 실시간 집중도 통계
        String statsKey = "stats:concentration:" + alert.getDeviceId();
        redisTemplate.opsForZSet().add(statsKey, alert.getConcentration(),
                alert.getTimestamp().toEpochMilli());

        // 24시간 이전 데이터 삭제
        long oneDayAgo = Instant.now().minus(Duration.ofDays(1)).toEpochMilli();
        redisTemplate.opsForZSet().removeRangeByScore(statsKey, 0, oneDayAgo);

        log.info("[실시간 통계 업데이트] deviceId: {}", alert.getDeviceId());
    }

    public void updateRankingData(Alert alert) {
        double focusScore = calculateFocusScore(alert);

        if (focusScore != 0) {
            // 실시간 랭킹 업데이트
            String realtimeRankingKey = "ranking:focus:realtime";
            redisTemplate.opsForZSet().incrementScore(realtimeRankingKey,
                    "user:" + alert.getUserId(), focusScore);

            log.info("[랭킹 업데이트] userId: {}, score: {}", alert.getUserId(), focusScore);
        }
    }

    private double calculateFocusScore(Alert alert) {
        return switch (alert.getAlertType()) {
            case "FOCUS_LOST" -> -10.0;
            case "CONCENTRATION_HIGH" -> 5.0;
            case "STUDY_COMPLETE" -> alert.getStudyDuration() * 0.1;
            case "DISTRACTION_DETECTED" -> -3.0;
            case "OPTIMAL_FOCUS" -> 8.0;
            default -> 0.0;
        };
    }

    public Double getCurrentFocusScore(String userId) {
        String realtimeRankingKey = "ranking:focus:realtime";
        return redisTemplate.opsForZSet().score(realtimeRankingKey, "user:" + userId);
    }
}
