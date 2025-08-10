package com.nabang.challenge.service;

import com.nabang.challenge.dto.ChallengeProgressDto;
import com.nabang.challenge.dto.ChallengeResponseDto;
import com.nabang.device.service.DeviceMappingService;
import com.nabang.summary.client.DailySummaryClient;
import com.nabang.summary.client.DailySummaryDto;
import com.nabang.userChallenge.service.UserChallengeService;
import feign.FeignException;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.stereotype.Service;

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
        String deviceId = deviceMappingService.getDeviceIdForUser(userId);

        List<ChallengeResponseDto> challenges = challengeService.getActiveChallenges();

        // fastapi에서 일별 요약 조회
        // 최근 1개만 요청
        // 최근 1개만 요청
        List<DailySummaryDto> summaries = dailySummaryClient.getDailySummary(deviceId, 1);
        int actualTime = summaries.isEmpty() ? 0 : summaries.get(0).getSumPureStudyTime();

        return challenges.stream().map(ch -> {
            int req = ch.getRequirements();
            boolean done = actualTime >= req;
            if (done) {
                try {
                    userChallengeService.completeChallenge(userId, ch.getChallengeId(), ch.getScore());
                } catch (Exception ignored) {}
            }
            return new ChallengeProgressDto(
                    ch.getChallengeId(),
                    ch.getTitle(),
                    req,
                    actualTime,
                    done
            );
        }).collect(Collectors.toList());
    }
}
