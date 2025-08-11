package com.nabang.common.util;

import com.nabang.summary.client.DailySummaryRawClient;
import jakarta.annotation.PostConstruct;
import lombok.extern.slf4j.Slf4j;
import org.springframework.stereotype.Component;

import java.util.Arrays;

@Component
@Slf4j
public class FeignTypeProbe {

    @PostConstruct
    public void probe() {
        try {
            boolean exists = Arrays.stream(DailySummaryRawClient.class.getMethods())
                    .anyMatch(method -> method.getName().equals("getDailySummary"));
            if (!exists) {
                log.warn("[DailySummaryRawClient] getDailySummary 메서드를 찾지 못했습니다.");
            }
        } catch (Exception e) {
            log.warn("Feign 타입 점검 경고: {}", e.toString());
        }
    }
}
