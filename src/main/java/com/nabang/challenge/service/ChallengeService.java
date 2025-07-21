package com.nabang.challenge.service;

import com.nabang.challenge.dto.ChallengeRequestDto;
import com.nabang.challenge.dto.ChallengeResponseDto;

import java.util.List;

public interface ChallengeService {
    // Challenge 생성
    ChallengeResponseDto createChallenge(ChallengeRequestDto challengeRequestDto);

    // 현재 진행중인 챌린지 모두 조회
    List<ChallengeResponseDto> getAliveAllChallenges();

    // 현재 만료된 챌린지 모두 조회
    List<ChallengeResponseDto> getExpiredAllChallenges();
}
