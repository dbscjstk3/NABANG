package com.nabang.challenge.service;

import com.nabang.challenge.dto.ChallengeProgressDto;
import com.nabang.challenge.dto.ChallengeResponseDto;
import com.nabang.device.service.DeviceMappingService;
import com.nabang.summary.client.DailySummaryClient;
import com.nabang.summary.client.DailySummaryDto;
import com.nabang.userChallenge.service.UserChallengeService;
import feign.codec.DecodeException;
import jakarta.persistence.EntityNotFoundException;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.stereotype.Service;

import java.util.Collections;
import java.util.List;
import java.util.stream.Collectors;

@Slf4j
@Service
@RequiredArgsConstructor
public class ChallengeProgressServiceImpl implements ChallengeProgressService {

    private final ChallengeService challengeService;
    private final DeviceMappingService deviceMappingService;
    private final DailySummaryClient dailySummaryClient;
    private final UserChallengeService userChallengeService;

    @Override
    public List<ChallengeProgressDto> getTodayProgress(Long userId) {
        // 1) userId -> deviceId 매핑
        final String deviceId;
        try {
            deviceId = deviceMappingService.getDeviceIdForUser(userId);
        } catch (EntityNotFoundException e) {
            log.warn("userId={} 에 대한 deviceId 매핑 없음", userId);
            // 챌린지 자체는 내려주되 진행률은 0으로
            return buildWithProgress(
                    challengeService.getActiveChallenges(),
                    /*actualTimeMinutes=*/0,
                    userId
            );
        }

        // 2) 오늘 활성 챌린지 목록
        List<ChallengeResponseDto> challenges = challengeService.getActiveChallenges();

        // 3) FastAPI에서 일별 요약(최근 1건) 조회
        int actualTimeMinutes = 0;
        try {
            final List<DailySummaryDto> summaries = dailySummaryClient.getDailySummary(deviceId, 1);
            if (summaries != null && !summaries.isEmpty()) {
                actualTimeMinutes = Math.max(0, summaries.get(0).getSumPureStudyTime());
            }
        } catch (DecodeException de) {
            // 디코딩 실패(배열↔단일 불일치 등). 원인 로깅
            Throwable cause = de.getCause();
            if (cause instanceof com.fasterxml.jackson.databind.exc.MismatchedInputException) {
                log.warn("Jackson MismatchedInputException: deviceId={} msg={}", deviceId, cause.getMessage());
            } else {
                log.warn("DecodeException: deviceId={} msg={}", deviceId, de.getMessage());
            }

            // 폴백: latest 단일 엔드포인트 재시도
            try {
                DailySummaryDto latest = dailySummaryClient.getLatestDailySummary(deviceId);
                if (latest != null) {
                    actualTimeMinutes = Math.max(0, latest.getSumPureStudyTime());
                }
            } catch (Exception ie) {
                log.warn("latest 폴백도 실패 deviceId={} msg={}", deviceId, ie.getMessage());
            }
        } catch (feign.FeignException.NotFound nf) {
            // 요약이 아직 없을 수 있음(신규 유저/데이터 미유입)
            log.info("FastAPI daily summary 없음: deviceId={}", deviceId);
        } catch (Exception e) {
            log.error("FastAPI daily summary 조회 실패 deviceId={}: {}", deviceId, e.getMessage());
        }

        // 4) 진행률 + 완료 처리
        return buildWithProgress(challenges, actualTimeMinutes, userId);
    }

    private List<ChallengeProgressDto> buildWithProgress(
            List<ChallengeResponseDto> challenges,
            int actualTimeMinutes,
            Long userId
    ) {
        if (challenges == null) challenges = Collections.emptyList();

        final int progress = actualTimeMinutes; // requirements(분)과 sum_pure_study_time(분) 동일 단위

        return challenges.stream().map(ch -> {
            int requirement = ch.getRequirements(); // 분 단위
            boolean completed = progress >= requirement;

            if (completed) {
                // 이미 완료된 경우 unique key 제약으로 예외가 날 수 있으므로 안전하게 처리
                try {
                    userChallengeService.completeChallenge(userId, ch.getChallengeId(), ch.getScore());
                } catch (Exception ignore) {
                    // 중복 완료, 동시성 등은 무시(서비스 레벨에서 멱등)
                }
            }

            return new ChallengeProgressDto(
                    ch.getChallengeId(),
                    ch.getTitle(),
                    requirement,
                    progress,
                    completed
            );
        }).collect(Collectors.toList());
    }
}
