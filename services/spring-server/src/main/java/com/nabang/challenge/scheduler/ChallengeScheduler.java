package com.nabang.challenge.scheduler;

import com.nabang.challenge.entity.Challenge;
import com.nabang.challenge.repository.ChallengeRepository;
import lombok.RequiredArgsConstructor;
import org.springframework.scheduling.annotation.Scheduled;
import org.springframework.stereotype.Component;

import java.time.LocalDateTime;
import java.util.List;

@Component
@RequiredArgsConstructor
public class ChallengeScheduler {

    private final ChallengeRepository challengeRepository;

    @Scheduled(cron = "0 0 3 * * *")
    public void generateDailyChallenges() {
        LocalDateTime today = LocalDateTime.now().withHour(0).withMinute(0).withSecond(0).withNano(0);
        LocalDateTime end = today.plusDays(1).minusSeconds(1);

        if (challengeRepository.existsByStartedAtBetween(today, end)){
            return;
        }

        List<Challenge> challenges = List.of(
                Challenge.builder()
                        .title("일일 공부시간 1시간 넘기")
                        .requirements(60) // 분 기준
                        .startedAt(today)
                        .finishedAt(end)
                        .score(10)
                        .build(),
                Challenge.builder()
                        .title("일일 집중도 70% 넘기")
                        .requirements(70)
                        .startedAt(today)
                        .finishedAt(end)
                        .score(10)
                        .build(),
                Challenge.builder()
                        .title("일일 목표 달성하기")
                        .requirements(1)
                        .startedAt(today)
                        .finishedAt(end)
                        .score(15)
                        .build()
        );

        challengeRepository.saveAll(challenges);
    }

}
