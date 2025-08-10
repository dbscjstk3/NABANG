package com.nabang.userChallenge.service;

import com.nabang.challenge.repository.ChallengeRepository;
import com.nabang.userChallenge.entity.UserChallenge;
import com.nabang.userChallenge.repository.UserChallengeRepository;
import com.nabang.userTier.service.UserTierService;
import jakarta.persistence.EntityNotFoundException;
import jakarta.transaction.Transactional;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;

import java.time.LocalDateTime;
import java.util.List;

@Service
@RequiredArgsConstructor
public class UserChallengeServiceImpl implements UserChallengeService {

    private final UserChallengeRepository userChallengeRepository;
    private final UserTierService userTierService;
    private final ChallengeRepository challengeRepository;

    @Override
    @Transactional
    public UserChallenge completeChallenge(Long userId, Long challengeId, int score) {

        // 이미 완료 기록이 있으면 넘어감
        if (userChallengeRepository.existsByUserIdAndChallengeId(userId, challengeId)) {
            return null;
        }

        // 경험치 지급 1회
        userTierService.addExp(userId, score);

        // 완료 기록 저장
        UserChallenge uc = UserChallenge.builder()
                .userId(userId)
                .challengeId(challengeId)
                .completedAt(LocalDateTime.now())
                .build();

        return userChallengeRepository.save(uc);
    }

    @Override
    @Transactional
    public List<UserChallenge> getCompletedByUser(Long userId) {
        return userChallengeRepository.findByUserId(userId);
    }

    @Override
    public int getScoreOf(Long challengeId) {
        return challengeRepository.findById(challengeId)
                .orElseThrow(() -> new EntityNotFoundException("[Challenge] 조회 실패: " + challengeId))
                .getScore();
    }

}
