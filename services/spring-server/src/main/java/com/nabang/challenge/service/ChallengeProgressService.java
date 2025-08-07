package com.nabang.challenge.service;

import com.nabang.challenge.dto.ChallengeProgressDto;

import java.util.List;

public interface ChallengeProgressService {
    /**
     * userId에 대해 오늘 진행중인 챌린지 목록과 각 챌린지의 진행률, 달성 여부를 계산
     */
    List<ChallengeProgressDto> getTodayProgress(Long userId);
}
