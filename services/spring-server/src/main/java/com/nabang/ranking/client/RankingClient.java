package com.nabang.ranking.client;

import org.springframework.cloud.openfeign.FeignClient;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;

import java.util.List;

@FeignClient(
        name = "fastapi",
        contextId = "rankingClient",
        url = "${fastapi.base-url}",
        path = "/api/fastapi"
    )

public interface RankingClient {

    @GetMapping("/ranking/study_time")
    List<DeviceRankingDto> getStudyTimeRanking(@RequestParam("top_n") int topN);
}
