package com.nabang.challenge.service;

import com.nabang.challenge.dto.ChallengeRequestDto;
import com.nabang.challenge.dto.ChallengeResponseDto;

import java.util.List;

public interface ChallengeService {
    ChallengeResponseDto createChallenge(ChallengeRequestDto dto);
    List<ChallengeResponseDto> getTodayChallenges();
}
