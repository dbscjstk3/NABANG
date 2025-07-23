package com.nabang.challenge.service;

import com.nabang.challenge.dto.ChallengeRequestDto;
import com.nabang.challenge.dto.ChallengeResponseDto;
import com.nabang.challenge.entity.Challenge;
import com.nabang.challenge.repository.ChallengeRepository;
import jakarta.transaction.Transactional;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.stereotype.Service;

import java.time.LocalDateTime;
import java.util.List;
import java.util.stream.Collectors;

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

    @Override
    public List<ChallengeResponseDto> getAliveAllChallenges() {
        List<Challenge> challenges = challengeRepository.findByFinishedAtAfter(LocalDateTime.now());
        return challenges.stream()
                .map(ChallengeResponseDto::new)
                .collect(Collectors.toList());
    }

    @Override
    public List<ChallengeResponseDto> getExpiredAllChallenges() {
        List<Challenge> challenges = challengeRepository.findByFinishedAtBefore(LocalDateTime.now());
        return challenges.stream()
                .map(ChallengeResponseDto::new)
                .collect(Collectors.toList());
    }
}
