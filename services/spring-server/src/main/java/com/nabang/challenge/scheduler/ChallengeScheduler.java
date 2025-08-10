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
import java.time.ZoneId;

@Slf4j
@Component
@RequiredArgsConstructor
public class ChallengeScheduler {

    private final ChallengeService service;

    @Scheduled(cron = "0 0 0 * * *", zone = "Asia/Seoul")
    public void generateDailyChallenges() {
        log.info("[Scheduler] 00시 - 오늘 챌린지 생성");

        if (service.hasTodayChallenges()) {
            log.info("오늘의 챌린지가 이미 생성되어 있습니다.");
            return;
        }

        ZoneId KST = ZoneId.of("Asia/Seoul");
        LocalDate today = LocalDate.now(KST);
        LocalDateTime start = LocalDateTime.of(today, LocalTime.MIDNIGHT);
        LocalDateTime end   = start.plusDays(1);

        service.createChallenge(ChallengeRequestDto.builder()
                .title("일일 순공 1시간 넘기")
                .requirements(60)
                .startedAt(start)
                .finishedAt(end)
                .score(10)
                .build()
        );
        service.createChallenge(ChallengeRequestDto.builder()
                .title("일일 순공 3시간 넘기")
                .requirements(180)
                .startedAt(start)
                .finishedAt(end)
                .score(20)
                .build()
        );
        service.createChallenge(ChallengeRequestDto.builder()
                .title("일일 순공 5시간 넘기")
                .requirements(300)
                .startedAt(start)
                .finishedAt(end)
                .score(30)
                .build()
        );

        log.info("[Scheduler] 오늘 챌린지 3개 생성 완료");
    }
}
