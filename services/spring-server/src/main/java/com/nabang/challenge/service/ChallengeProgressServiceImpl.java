package com.nabang.challenge.service;

import com.nabang.challenge.dto.ChallengeProgressDto;
import com.nabang.challenge.dto.ChallengeResponseDto;
import com.nabang.device.service.DeviceMappingService;
import com.nabang.summary.client.DailySummaryClient;
import com.nabang.summary.client.DailySummaryDto;
import com.nabang.userChallenge.service.UserChallengeService;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;

import java.util.List;
import java.util.stream.Collectors;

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
        DailySummaryDto summary = dailySummaryClient.getDailySummary(deviceId);
        int actualTime = summary.getSumPureStudyTime();

        // 챌린지별 진행률 계산, 완료 여부
        return challenges.stream().map(ch -> {
            int req = ch.getRequirements();
            boolean done = actualTime >= req;

            // 완료 시 저장
            if (done) {
                try {
                    userChallengeService.completeChallenge(userId, ch.getChallengeId(), ch.getScore());
                } catch (Exception e) {
                    // 이미 저장되었을 경우
                }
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
