package com.nabang.ranking.client;

import org.springframework.cloud.openfeign.FeignClient;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestParam;

import java.util.List;

@FeignClient(name = "fastapi-ranking", url = "${fastapi.url")
public interface RankingClient {
    /**
     * fastapi : /api/fastapi/ranking/study_time?top_n={topN}
     * 반환 JSON: [{"user_id":"1001","study_time":75.0},…]
     * 여기서 userId가 deviceId가 됨
     */
    @GetMapping("/api/fastapi/ranking/study_time")
    List<DeviceRankingDto> getStudyTimeRanking(@RequestParam("top_n") int topN);
}
