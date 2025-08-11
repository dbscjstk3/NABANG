package com.nabang.summary.config;

import com.nabang.summary.client.DailySummaryRawClient;
import jakarta.annotation.PostConstruct;
import lombok.extern.slf4j.Slf4j;
import org.springframework.context.annotation.Configuration;

@Slf4j
@Configuration
public class FeignTypeProbe {
    @PostConstruct
    public void probe() throws NoSuchMethodException {
        var t = DailySummaryRawClient.class
                .getMethod("getDailySummary", String.class, int.class)
                .getGenericReturnType();
        log.info("DailySummaryClient#getDailySummary returnType => {}", t.getTypeName());
        // 기대 로그: java.util.List<com.nabang.summary.client.DailySummaryDto>
    }
}

