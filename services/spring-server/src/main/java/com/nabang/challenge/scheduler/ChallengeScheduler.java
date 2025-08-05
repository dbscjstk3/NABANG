package com.nabang.challenge.scheduler;

import com.nabang.challenge.dto.ChallengeRequestDto;
import com.nabang.challenge.service.ChallengeService;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.scheduling.annotation.Scheduled;
import org.springframework.stereotype.Component;

import java.time.LocalDateTime;
import java.time.LocalDate;

@Slf4j
@Component
@RequiredArgsConstructor
public class ChallengeScheduler {

    private final ChallengeService service;

    @Scheduled(cron = "0 0 3 * * *", zone = "Asia/Seoul")  // 매일 오전 3시
    public void generateDailyChallenges() {
        log.info("[Scheduler] 3시 - 오늘의 챌린지 생성 시도");

        LocalDateTime todayStart = LocalDate.now().atTime(3,0);
        LocalDateTime todayEnd   = todayStart.plusDays(1).minusSeconds(1);

        // 이미 생성된 경우 스킵
        if (!service.getTodayChallenges().isEmpty()) {
            log.info("이미 오늘 챌린지가 생성되어 있습니다.");
            return;
        }

        // 챌린지 1
        service.createChallenge(
                ChallengeRequestDto.builder()
                        .title("일일 공부시간 1시간 넘기")
                        .requirements(60)
                        .startedAt(todayStart)
                        .finishedAt(todayEnd)
                        .score(10)
                        .build()
        );

        // 챌린지 2
        service.createChallenge(
                ChallengeRequestDto.builder()
                        .title("일일 집중도 70% 넘기")
                        .requirements(70)
                        .startedAt(todayStart)
                        .finishedAt(todayEnd)
                        .score(10)
                        .build()
        );

        // 챌린지 3
        service.createChallenge(
                ChallengeRequestDto.builder()
                        .title("일일 목표 달성하기")
                        .requirements(1)
                        .startedAt(todayStart)
                        .finishedAt(todayEnd)
                        .score(15)
                        .build()
        );

        log.info("[Scheduler] 오늘의 챌린지 3개 생성 완료");
    }
}
