package userDailyLog.scheduler;

import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.stereotype.Component;
import userDailyLog.repository.UserDailyLogRepository;
import userDailyLog.service.DailyLogAggregationService;

@Slf4j
@RequiredArgsConstructor
@Component
public class DailyLogScheduler {

    private DailyLogAggregationService aggregationService;
    private final UserDailyLogRepository userDailyLogRepository;
}
