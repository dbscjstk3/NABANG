package com.nabang.summary.client;

import org.springframework.cloud.openfeign.FeignClient;
import org.springframework.web.bind.annotation.*;

@FeignClient(
        name = "fastapi",
        contextId = "dailySummaryRawClient", // 기존 빈과 충돌 방지
        url = "${fastapi.base-url}",
        path = "/api/fastapi"
)
public interface DailySummaryRawClient {

    // 배열 응답 (문자열로 수신)
    @GetMapping("/summary/daily/{deviceId}")
    String getDailySummaryRaw(
            @PathVariable("deviceId") String deviceId,
            @RequestParam(name = "limit", defaultValue = "7") int limit
    );

    // 최근 1건 (단일/배열 상관없이 문자열로 수신)
    @GetMapping("/summary/daily/latest/{deviceId}")
    String getLatestDailySummaryRaw(@PathVariable("deviceId") String deviceId);
}
