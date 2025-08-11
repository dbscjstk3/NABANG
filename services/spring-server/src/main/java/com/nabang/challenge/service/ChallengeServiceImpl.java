package com.nabang.challenge.service;

import com.nabang.challenge.dto.ChallengeRequestDto;
import com.nabang.challenge.dto.ChallengeResponseDto;
import com.nabang.challenge.entity.Challenge;
import com.nabang.challenge.repository.ChallengeRepository;
import jakarta.transaction.Transactional;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.stereotype.Service;

import java.time.LocalDate;
import java.time.LocalDateTime;
import java.time.ZoneId;
import java.util.List;

@Service
@RequiredArgsConstructor
@Slf4j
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
        ZoneId KST = ZoneId.of("Asia/Seoul");
        LocalDateTime now = LocalDateTime.now(KST);
        var list = repo.findByStartedAtLessThanEqualAndFinishedAtGreaterThanEqual(now, now);
        log.debug("[challenge] now={}, activeCount={}", now, list.size());
        return list.stream().map(ChallengeResponseDto::new).toList();
    }

    @Override
    public boolean hasTodayChallenges() {
        ZoneId KST = ZoneId.of("Asia/Seoul");
        LocalDate today = LocalDate.now(KST);
        LocalDateTime start = today.atStartOfDay();
        LocalDateTime end   = start.plusDays(1).minusNanos(1);
        return repo.existsByStartedAtBetween(start, end);
    }
}