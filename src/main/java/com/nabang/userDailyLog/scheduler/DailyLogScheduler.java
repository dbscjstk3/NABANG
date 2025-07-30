package com.nabang.userDailyLog.scheduler;

import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.scheduling.annotation.Scheduled;
import org.springframework.stereotype.Component;
import com.nabang.userDailyLog.dto.AggregatedDailyLog;
import com.nabang.userDailyLog.entity.UserDailyLog;
import com.nabang.userDailyLog.repository.UserDailyLogRepository;
import com.nabang.userDailyLog.service.DailyLogAggregationService;

import java.util.List;

@Slf4j
@RequiredArgsConstructor
@Component
public class DailyLogScheduler {

    private final DailyLogAggregationService aggregationService;
    private final UserDailyLogRepository userDailyLogRepository;

    // 매일 새벽 3시
    @Scheduled(cron = "0 0 3 * * *")
    public void aggregateDailyLogs() {
        log.info("[DailyLogScheduler] 1일 전 데이터 집계 및 저장 시작");

        List<AggregatedDailyLog> aggregatedLogs = aggregationService.aggregatedYesterday();

        aggregatedLogs.forEach(dailyLog -> {
            // MySQL 저장
            UserDailyLog userDailyLog = UserDailyLog.builder()
                    .userId(dailyLog.getUserId())
                    .logDate(dailyLog.getLogDate())
                    .avgConcentration(dailyLog.getAvgConcentration())
                    .pureStudyTime(dailyLog.getPureStudyTime())
                    .build();

            userDailyLogRepository.save(userDailyLog);
        });

        log.info("[DailyLogScheduler] 총 {} 건 저장 완료", aggregatedLogs.size());
    }
}
