package com.nabang.challenge.service;

import com.nabang.challenge.dto.ChallengeRequestDto;
import com.nabang.challenge.dto.ChallengeResponseDto;
import com.nabang.challenge.entity.Challenge;

import java.util.List;

public interface ChallengeService {
    ChallengeResponseDto createChallenge(ChallengeRequestDto dto);

    // 진행 중인 오늘 챌린지 목록 조회
    List<ChallengeResponseDto> getActiveChallenges();

    // 오늘 3시 기준에 이미 생성됐는지 여부
    boolean hasTodayChallenges();
}
