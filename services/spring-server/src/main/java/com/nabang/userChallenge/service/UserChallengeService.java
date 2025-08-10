package com.nabang.userChallenge.service;

import com.nabang.userChallenge.entity.UserChallenge;

import java.util.List;

public interface UserChallengeService {
    // 완료 기록 남기기
    UserChallenge completeChallenge(Long userId, Long challengeId, int score);

    // 유저가 완료한 챌린지 목록 조회
    List<UserChallenge> getCompletedByUser(Long userId);

    int getScoreOf(Long challengeId);
}
