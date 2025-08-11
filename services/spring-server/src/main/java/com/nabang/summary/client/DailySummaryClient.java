package com.nabang.summary.client;

import com.nabang.summary.config.FeignSupportConfig;
import org.springframework.cloud.openfeign.FeignClient;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.RequestParam;

import java.util.List;

@FeignClient(
        name = "fastapi-summary",
        url = "${FASTAPI_URL:http://fastapi:8000}",
        configuration = FeignSupportConfig.class
)
public interface DailySummaryClient {

    @GetMapping("/api/fastapi/summary/daily/{deviceId}")
    List<DailySummaryDto> getDailySummary(
            @PathVariable("deviceId") String deviceId,
            @RequestParam(name = "limit", defaultValue = "7") int limit
    );

    @GetMapping("/api/fastapi/summary/daily/latest/{deviceId}")
    DailySummaryDto getLatestDailySummary(@PathVariable("deviceId") String deviceId);
}
