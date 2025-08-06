package com.nabang.userChallenge.service;

import com.nabang.userChallenge.entity.UserChallenge;
import com.nabang.userChallenge.repository.UserChallengeRepository;
import jakarta.transaction.Transactional;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;

import java.time.LocalDateTime;
import java.util.List;

@Service
@RequiredArgsConstructor
public class UserChallengeServiceImpl implements UserChallengeService {

    private final UserChallengeRepository userChallengeRepository;

    @Override
    @Transactional
    public UserChallenge completeChallenge(Long userId, Long challengeId) {
        if (userChallengeRepository.existsByUserIdAndChallengeId(userId, challengeId)) {
            throw new IllegalArgumentException("UserChallenge already exists");
        }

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
}
