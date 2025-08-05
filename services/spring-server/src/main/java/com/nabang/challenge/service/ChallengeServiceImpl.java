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
    public List<ChallengeResponseDto> getTodayChallenges() {
        LocalDateTime start = LocalDate.now().atStartOfDay();
        LocalDateTime end   = start.plusDays(1).minusSeconds(1);

        return repo.findByStartedAtBetween(start, end).stream()
                .map(ChallengeResponseDto::new)
                .collect(Collectors.toList());
    }
}
