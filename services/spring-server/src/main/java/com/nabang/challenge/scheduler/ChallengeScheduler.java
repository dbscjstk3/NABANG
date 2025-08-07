package com.nabang.challenge.scheduler;

import com.nabang.challenge.dto.ChallengeRequestDto;
import com.nabang.challenge.service.ChallengeService;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.scheduling.annotation.Scheduled;
import org.springframework.stereotype.Component;

import java.time.LocalDate;
import java.time.LocalDateTime;
import java.time.LocalTime;

@Slf4j
@Component
@RequiredArgsConstructor
public class ChallengeScheduler {

    private final ChallengeService service;

    @Scheduled(cron = "0 0 3 * * *", zone = "Asia/Seoul")
    public void generateDailyChallenges() {
        log.info("[Scheduler] 3시 - 오늘 챌린지 생성");

        if (service.hasTodayChallenges()) {
            log.info("오늘의 챌린지가 이미 생성되어 있습니다.");
            return;
        }

        LocalDate today = LocalDate.now();
        LocalDateTime start = LocalDateTime.of(today, LocalTime.of(3, 0));
        LocalDateTime end   = start.plusDays(1);

        service.createChallenge(ChallengeRequestDto.builder()
                .title("일일 공부시간 1시간 넘기")
                .requirements(60)
                .startedAt(start)
                .finishedAt(end)
                .score(10)
                .build()
        );
        service.createChallenge(ChallengeRequestDto.builder()
                .title("일일 집중도 70% 넘기")
                .requirements(70)
                .startedAt(start)
                .finishedAt(end)
                .score(10)
                .build()
        );
        service.createChallenge(ChallengeRequestDto.builder()
                .title("일일 목표 달성하기")
                .requirements(1)
                .startedAt(start)
                .finishedAt(end)
                .score(15)
                .build()
        );

        log.info("[Scheduler] 오늘 챌린지 3개 생성 완료");
    }
}
