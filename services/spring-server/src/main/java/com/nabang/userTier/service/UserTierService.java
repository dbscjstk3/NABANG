package com.nabang.userTier.service;

import com.nabang.userTier.constant.Tier;
import com.nabang.userTier.constant.TierRules;
import com.nabang.userTier.entity.UserTier;
import com.nabang.userTier.repository.UserTierRepository;
import jakarta.persistence.EntityNotFoundException;
import jakarta.transaction.Transactional;
import lombok.RequiredArgsConstructor;
import org.springframework.dao.DataAccessException;
import org.springframework.data.redis.core.StringRedisTemplate;
import org.springframework.stereotype.Service;

import java.time.Duration;

@Service
@RequiredArgsConstructor
public class UserTierService {

    private final UserTierRepository userTierRepository;

    private final StringRedisTemplate stringRedisTemplate;

    @Transactional
    public UserTier createDefaultTier(Long userId) {
        UserTier userTier = UserTier.builder()
                .userId(userId)
                .tier(Tier.EGG)
                .pureStudyTime(0)
                .exPoint(0)
                .build();
        return userTierRepository.save(userTier);
    }

    private String dedupKey(Long userId, String minuteTs) {
        // minuteTs: "2025-08-09T02:31:00Z" (UTC 분 키)
        return "tier:dedup:%d:%s".formatted(userId, minuteTs);
    }

    @Transactional
    public void addStudyMinutesIdempotent(Long userId, int deltaMinutes, String minuteTs) {
        if (deltaMinutes <= 0) return;

        // 1) 멱등 체크 (같은 userId+minuteTs는 한 번만 반영)
        boolean firstSeen = false;
        try {
            firstSeen = Boolean.TRUE.equals(
                    stringRedisTemplate.opsForValue().setIfAbsent(
                            dedupKey(userId, minuteTs), "1", Duration.ofDays(60)
                    )
            );
        } catch (DataAccessException e) {
            // Redis 장애 시에도 DB 갱신은 진행 (멱등성은 일시 약화)
            firstSeen = true;
        }
        if (!firstSeen) return;

        // 2) UserTier 로드 or 생성
        UserTier ut = userTierRepository.findById(userId).orElseGet(() ->
                UserTier.builder()
                        .userId(userId)
                        .tier(Tier.EGG)
                        .pureStudyTime(0)
                        .exPoint(0)
                        .build()
        );

        // 3) 누적/경험치 갱신
        int newPure = Math.max(0, ut.getPureStudyTime() + deltaMinutes);
        int newExp  = Math.max(0, ut.getExPoint() + deltaMinutes); // 규칙 자유

        ut = UserTier.builder()
                .userId(ut.getUserId())
                .pureStudyTime(newPure)
                .exPoint(newExp)
                .tier(TierRules.computeTier(newPure))
                .build();

        userTierRepository.save(ut);
    }

    @Transactional
    public void addExp(Long userId, int score) {
        UserTier userTier = userTierRepository.findByUserId(userId)
                .orElseThrow(() -> new EntityNotFoundException("[Tier] 조회 실패: " + userId));

        int exPoint = userTier.getExPoint();
        userTier.setExPoint(exPoint + score);
    }

    @Transactional
    public UserTier getOrCreate(Long userId) {
        return userTierRepository.findById(userId)
                .orElseGet(() -> userTierRepository.save(
                        UserTier.builder()
                                .userId(userId)
                                .tier(Tier.EGG)
                                .pureStudyTime(0)
                                .exPoint(0)
                                .build()
                ));
    }
}
