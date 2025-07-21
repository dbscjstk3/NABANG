package com.nabang.challenge.service;

import com.nabang.challenge.dto.ChallengeRequestDto;
import com.nabang.challenge.dto.ChallengeResponseDto;
import com.nabang.challenge.entity.Challenge;
import com.nabang.challenge.repository.ChallengeRepository;
import jakarta.transaction.Transactional;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.stereotype.Service;

@Slf4j
@Service
@RequiredArgsConstructor
public class ChallengeServiceImpl implements ChallengeService {

    private final ChallengeRepository challengeRepository;

    @Transactional
    @Override
    public ChallengeResponseDto createChallenge(ChallengeRequestDto challengeRequestDto) {
        Challenge challenge = challengeRequestDto.toEntity(challengeRequestDto);
        challengeRepository.save(challenge);
        return new ChallengeResponseDto(challenge);
    }
}
