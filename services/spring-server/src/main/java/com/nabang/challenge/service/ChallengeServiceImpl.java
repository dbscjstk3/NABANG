package com.nabang.challenge.service;

import com.nabang.challenge.dto.ChallengeRequestDto;
import com.nabang.challenge.dto.ChallengeResponseDto;
import com.nabang.challenge.entity.Challenge;
import com.nabang.challenge.repository.ChallengeRepository;
import jakarta.transaction.Transactional;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;

import java.time.LocalDate;
import java.time.LocalDateTime;
import java.time.LocalTime;
import java.time.ZoneId;
import java.util.List;
import java.util.stream.Collectors;

@Service
@RequiredArgsConstructor
public class ChallengeServiceImpl implements ChallengeService {

    private final ChallengeRepository repo;

    @Transactional
    @Override
    public ChallengeResponseDto createChallenge(ChallengeRequestDto dto) {
        Challenge saved = repo.save(dto.toEntity());
        return new ChallengeResponseDto(saved);
    }

    @Override
    public List<ChallengeResponseDto> getActiveChallenges() {
        LocalDateTime now = LocalDateTime.now();
        return repo.findByStartedAtLessThanEqualAndFinishedAtGreaterThanEqual(now, now)
                .stream()
                .map(ChallengeResponseDto::new)
                .collect(Collectors.toList());
    }

    @Override
    public boolean hasTodayChallenges() {
        // Asia/Seoul 00:00 ~ +1일 00:00
        ZoneId KST = ZoneId.of("Asia/Seoul");
        LocalDate today = LocalDate.now(KST);
        LocalDateTime start = LocalDateTime.of(today, LocalTime.MIDNIGHT);
        LocalDateTime end   = start.plusDays(1);
        return repo.existsByStartedAtBetween(start, end);
    }
}