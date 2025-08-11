package com.nabang.challenge.service;

import com.fasterxml.jackson.core.type.TypeReference;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.nabang.challenge.dto.ChallengeProgressDto;
import com.nabang.challenge.dto.ChallengeResponseDto;
import com.nabang.device.service.DeviceMappingService;
import com.nabang.summary.client.DailySummaryDto;
import com.nabang.summary.client.DailySummaryRawClient;
import com.nabang.userChallenge.service.UserChallengeService;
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
    private final DailySummaryRawClient dailySummaryRawClient; // ✅ Raw 문자열 클라이언트
    private final UserChallengeService userChallengeService;
    private final ObjectMapper objectMapper; // Spring 기본 ObjectMapper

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

        // 3) FastAPI에서 일별 요약(최근 1건) 조회: 문자열로 받아 직접 파싱 (디코더 우회)
        int actualTimeMinutes = 0;
        try {
            // 우선 daily(limit=1) 호출
            String json = dailySummaryRawClient.getDailySummaryRaw(deviceId, 1);
            DailySummaryDto latest = parseLatest(json);

            // 혹시 빈 배열/파싱 실패면 latest 단일 엔드포인트 폴백
            if (latest == null) {
                String latestJson = dailySummaryRawClient.getLatestDailySummaryRaw(deviceId);
                latest = parseLatest(latestJson);
            }

            if (latest != null) {
                actualTimeMinutes = Math.max(0, latest.getSumPureStudyTime());
            }
        } catch (feign.FeignException.NotFound nf) {
            log.info("FastAPI daily summary 없음: deviceId={}", deviceId);
        } catch (Exception e) {
            log.error("FastAPI daily summary 조회 실패 deviceId={}: {}", deviceId, e.getMessage());
        }

        // 4) 진행률 + 완료 처리
        return buildWithProgress(challenges, actualTimeMinutes, userId);
    }

    /**
     * 배열/단일 JSON 모두를 받아 첫 요소 혹은 객체 하나를 파싱해 반환
     */
    private DailySummaryDto parseLatest(String json) {
        if (json == null || json.isBlank()) return null;
        try {
            String s = json.trim();
            if (s.startsWith("[")) {
                List<DailySummaryDto> arr = objectMapper.readValue(
                        s, new TypeReference<List<DailySummaryDto>>() {});
                return (arr != null && !arr.isEmpty()) ? arr.get(0) : null;
            }
            return objectMapper.readValue(s, DailySummaryDto.class);
        } catch (Exception ex) {
            log.warn("daily summary 파싱 실패: {}", ex.getMessage());
            return null;
        }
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
                    // 멱등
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
