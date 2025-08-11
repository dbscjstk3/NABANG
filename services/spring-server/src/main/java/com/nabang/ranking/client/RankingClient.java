package com.nabang.ranking.client;

import org.springframework.cloud.openfeign.FeignClient;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestParam;

import java.util.List;

@FeignClient(
        name = "fastapi-ranking",
        url = "${FASTAPI_BASE_URL:http://fastapi-server:8000}")
public interface RankingClient {

    @GetMapping("/api/fastapi/ranking/study_time")
    List<DeviceRankingDto> getStudyTimeRanking(@RequestParam("top_n") int topN);
}
