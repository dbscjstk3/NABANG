package com.nabang.summary.client;

import org.springframework.cloud.openfeign.FeignClient;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;

@FeignClient(name = "fastapi-summary", url = "${fastapi.url")
public interface DailySummaryClient {

    @GetMapping("/api/fastapi/summary/daily/{deviceId}")
    DailySummaryDto getDailySummary(@PathVariable("deviceId") Long deviceId);
}
