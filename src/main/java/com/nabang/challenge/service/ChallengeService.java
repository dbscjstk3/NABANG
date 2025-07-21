package com.nabang.challenge.service;

import com.nabang.challenge.dto.ChallengeRequestDto;
import com.nabang.challenge.dto.ChallengeResponseDto;

public interface ChallengeService {
    // Challenge 생성
    ChallengeResponseDto createChallenge(ChallengeRequestDto challengeRequestDto);
}
