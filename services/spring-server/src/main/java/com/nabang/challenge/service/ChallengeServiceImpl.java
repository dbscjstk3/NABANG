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
        // ✅ KST 기준의 "지금"으로 진행 중 판단
        var KST = ZoneId.of("Asia/Seoul");
        var now = LocalDateTime.now(KST);
        return repo.findByStartedAtLessThanEqualAndFinishedAtGreaterThanEqual(now, now)
                .stream()
                .map(ChallengeResponseDto::new)
                .collect(Collectors.toList());
    }

    @Override
    public boolean hasTodayChallenges() {
        // ✅ 오늘과 '겹치는' 챌린지 존재 여부
        var KST = ZoneId.of("Asia/Seoul");
        var today = LocalDate.now(KST);
        var start = today.atStartOfDay();     // 00:00
        var end   = start.plusDays(1);        // 다음날 00:00 (exclusive로 사용)

        // 레포지토리에 아래 exists 메서드 하나 추가 권장
        return !repo.findByStartedAtLessThanEqualAndFinishedAtGreaterThanEqual(end.minusNanos(1), start).isEmpty();
    }
}