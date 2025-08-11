package com.nabang.summary.config;

import com.nabang.summary.client.DailySummaryRawClient;
import jakarta.annotation.PostConstruct;
import lombok.extern.slf4j.Slf4j;
import org.springframework.context.annotation.Configuration;
import org.springframework.stereotype.Component;

import java.util.Arrays;

@Slf4j
@Component
public class FeignTypeProbe {
    @PostConstruct
    public void probe() {
        try {
            var m = Arrays.stream(com.nabang.summary.client.DailySummaryRawClient.class.getMethods())
                    .filter(mm -> mm.getName().equals("getDailySummary"))
                    .findFirst().orElse(null);
            if (m == null) {
                log.warn("[DailySummaryRawClient] getDailySummary 메서드를 찾지 못했습니다.");
            } else {
                log.info("[DailySummaryRawClient] 발견: {}{}", m.getName(), Arrays.toString(m.getParameterTypes()));
            }
        } catch (Throwable t) { // 어떤 예외도 삼킴
            log.warn("Feign 타입 점검 경고: {}", t.toString());
        }
    }
}

