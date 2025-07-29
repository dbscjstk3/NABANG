package com.nabang.mqtt.alert.service;

import com.nabang.mqtt.alert.entity.Alert;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.data.redis.core.RedisTemplate;
import org.springframework.stereotype.Service;

import java.time.Duration;
import java.time.Instant;
import java.time.LocalDate;
import java.time.format.DateTimeFormatter;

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

        // 일별 알림 카운트 증가
        updateDailyAlertCount(alert);

        log.info("[실시간 통계 업데이트] deviceId: {}", alert.getDeviceId());
    }

    public void updateRankingData(Alert alert) {
        double focusScore = calculateFocusScore(alert);

        if (focusScore != 0) {
            // 실시간 랭킹 업데이트
            String realtimeRankingKey = "ranking:focus:realtime";
            redisTemplate.opsForZSet().incrementScore(realtimeRankingKey,
                    "user:" + alert.getUserId(), focusScore);

            // 오늘 날짜 랭킹 업데이트
            String today = LocalDate.now().format(DateTimeFormatter.ofPattern("yyyy-MM-dd"));
            String dailyRankingKey = "ranking:focus:daily:" + today;
            redisTemplate.opsForZSet().incrementScore(dailyRankingKey,
                    "user:" + alert.getUserId(), focusScore);

            // 일별 랭킹은 7일간 보관
            redisTemplate.expire(dailyRankingKey, Duration.ofDays(7));

            log.info("[랭킹 업데이트] userId: {}, score: {}", alert.getUserId(), focusScore);
        }
    }

    private void updateDailyAlertCount(Alert alert) {
        String today = LocalDate.now().format(DateTimeFormatter.ofPattern("yyyy-MM-dd"));
        String countKey = "count:alerts:" + alert.getAlertType() + ":" + today;

        redisTemplate.opsForValue().increment(countKey);
        redisTemplate.expire(countKey, Duration.ofDays(30)); // 30일간 보관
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

    // 통계 조회 메서드들
    public Double getTodayFocusScore(String userId) {
        String today = LocalDate.now().format(DateTimeFormatter.ofPattern("yyyy-MM-dd"));
        String dailyRankingKey = "ranking:focus:daily:" + today;
        return redisTemplate.opsForZSet().score(dailyRankingKey, "user:" + userId);
    }

    public Long getDailyAlertCount(String alertType) {
        String today = LocalDate.now().format(DateTimeFormatter.ofPattern("yyyy-MM-dd"));
        String countKey = "count:alerts:" + alertType + ":" + today;
        String count = (String) redisTemplate.opsForValue().get(countKey);
        return count != null ? Long.parseLong(count) : 0L;
    }
}
