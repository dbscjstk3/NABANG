package com.nabang.summary.client;

import org.springframework.cloud.openfeign.FeignClient;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;

@FeignClient(
        name = "fastapi-summary",
        url = "${FASTAPI_URL:http://fastapi:8000}")
public interface DailySummaryClient {

    @GetMapping("/api/fastapi/summary/daily/{deviceId}")
    DailySummaryDto getDailySummary(@PathVariable("deviceId") String deviceId);
}
