package com.nabang.challenge.service;

import com.fasterxml.jackson.core.type.TypeReference;
import com.fasterxml.jackson.databind.ObjectMapper;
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
    private final ObjectMapper objectMapper; // Spring 기본 ObjectMapper 주입

    @Override
    public List<ChallengeProgressDto> getTodayProgress(Long userId) {
        // 1) userId -> deviceId 매핑
        final String deviceId;
        try {
            deviceId = deviceMappingService.getDeviceIdForUser(userId);
        } catch (EntityNotFoundException e) {
            log.warn("userId={} 에 대한 deviceId 매핑 없음", userId);
            return buildWithProgress(challengeService.getActiveChallenges(), 0, userId);
        }

        // 2) 오늘 활성 챌린지
        List<ChallengeResponseDto> challenges = challengeService.getActiveChallenges();

        // 3) FastAPI 일별 요약 조회
        int actualTimeMinutes = 0;
        try {
            // 정상: 배열로 받기
            final List<DailySummaryDto> summaries = dailySummaryClient.getDailySummary(deviceId, 1);
            if (summaries != null && !summaries.isEmpty()) {
                actualTimeMinutes = Math.max(0, summaries.get(0).getSumPureStudyTime());
            }
        } catch (DecodeException de) {
            // 배열↔단일 불일치 등 디코딩 실패 → latest로 폴백 (문자열 수신 후 직접 파싱)
            log.warn("DecodeException: daily→latest 폴백. deviceId={} msg={}", deviceId, de.getMessage());
            try {
                String json = dailySummaryClient.getLatestDailySummary(deviceId);
                if (json != null && !json.isBlank()) {
                    json = json.trim();
                    DailySummaryDto latest;
                    if (json.startsWith("[")) {
                        // 배열이 왔다면 첫 요소 사용
                        List<DailySummaryDto> arr = objectMapper.readValue(
                                json, new TypeReference<List<DailySummaryDto>>() {});
                        latest = (arr != null && !arr.isEmpty()) ? arr.get(0) : null;
                    } else {
                        // 단일 객체
                        latest = objectMapper.readValue(json, DailySummaryDto.class);
                    }
                    if (latest != null) {
                        actualTimeMinutes = Math.max(0, latest.getSumPureStudyTime());
                    }
                }
            } catch (Exception ie) {
                log.warn("latest 폴백도 실패 deviceId={} msg={}", deviceId, ie.getMessage());
            }
        } catch (feign.FeignException.NotFound nf) {
            log.info("FastAPI daily summary 없음: deviceId={}", deviceId);
        } catch (Exception e) {
            log.error("FastAPI daily summary 조회 실패 deviceId={}: {}", deviceId, e.getMessage());
        }

        // 4) 진행률 계산 및 완료 처리
        return buildWithProgress(challenges, actualTimeMinutes, userId);
    }

    private List<ChallengeProgressDto> buildWithProgress(
            List<ChallengeResponseDto> challenges,
            int actualTimeMinutes,
            Long userId
    ) {
        if (challenges == null) challenges = Collections.emptyList();

        final int progress = actualTimeMinutes; // 분 단위

        return challenges.stream().map(ch -> {
            int requirement = ch.getRequirements();
            boolean completed = progress >= requirement;

            if (completed) {
                try {
                    userChallengeService.completeChallenge(userId, ch.getChallengeId(), ch.getScore());
                } catch (Exception ignore) {
                    // 멱등 처리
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
