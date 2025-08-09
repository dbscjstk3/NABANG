package com.nabang.userTier.service;

import com.nabang.userTier.constant.Tier;
import com.nabang.userTier.constant.TierRules;
import com.nabang.userTier.entity.UserTier;
import com.nabang.userTier.repository.UserTierRepository;
import jakarta.transaction.Transactional;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;

@Service
@RequiredArgsConstructor
public class UserTierService {

    private final UserTierRepository userTierRepository;

    /**
     * 회원가입 직후 티어 기본 생성
     * @param userId
     * @param nickname
     */
    @Transactional
    public void createDefaultTier(Long userId, String nickname) {
        userTierRepository.findByUserId(userId).ifPresent(ut ->{});
        if (userTierRepository.findByUserId(userId).isEmpty()) {
            UserTier userTier = UserTier.builder()
                    .userId(userId)
                    .nickname(nickname)
                    .tier(Tier.EGG)
                    .pureStudyTime(0)
                    .exPoint(0)
                    .build();
            userTierRepository.save(userTier);
        }
    }

    /**
     * 조회
     * @param userId
     * @return
     */
    @Transactional
    public UserTier getUserTier(Long userId) {
        return userTierRepository.findByUserId(userId)
                .orElseThrow(() -> new IllegalArgumentException("[UserTier] 해당 아이디 찾지 못함: " + userId));
    }

    /**
     * 경험치 추가 + 티어 재계산
     * @param userId
     * @param delta
     * @return
     */
    @Transactional
    public UserTier addExp(Long userId, int delta) {
        UserTier userTier = getUserTier(userId);
        int newExp = Math.max(0, userTier.getExPoint() + delta);
        Tier newTier = TierRules.computeTier(newExp);

        userTier = UserTier.builder()
                .userId(userTier.getUserId())
                .nickname(userTier.getNickname())
                .pureStudyTime(userTier.getPureStudyTime())
                .exPoint(newExp)
                .tier(newTier)
                .build();
        return userTierRepository.save(userTier);
    }

    /**
     * 순공 시간 누적(분 단위) + 경험지 연동
     * @param userId
     * @param minutes
     * @return
     */
    @Transactional
    public UserTier addStudyMinutes(Long userId,  int minutes) {
        if (minutes <= 0) return getUserTier(userId);

        UserTier current = getUserTier(userId);
        int newMinutes = Math.max(0, current.getPureStudyTime() + minutes);
        int newExp = current.getExPoint() + minutes;
        Tier newTier = TierRules.computeTier(newExp);

        UserTier updated = UserTier.builder()
                .userId(current.getUserId())
                .nickname(current.getNickname())
                .pureStudyTime(newMinutes)
                .exPoint(newExp)
                .tier(newTier)
                .build();
        return userTierRepository.save(updated);
    }

}
