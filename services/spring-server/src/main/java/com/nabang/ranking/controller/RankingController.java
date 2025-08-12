package com.nabang.ranking.controller;

import com.nabang.ranking.dto.UserRankingDto;
import com.nabang.ranking.service.RankingService;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

import java.util.List;

@Slf4j
@RestController
@RequestMapping("/ranking")
@RequiredArgsConstructor
public class RankingController {

    private final RankingService rankingService;

    @GetMapping("/study-time")
    public ResponseEntity<List<UserRankingDto>> getUserStudyTimeRanking(
            @RequestParam(name = "top_n", defaultValue = "10") int topN
    ) {
        List<UserRankingDto> result = rankingService.getUserStudyTimeRanking(topN);
        log.info("[ranking] return size={}", result.size());
        return ResponseEntity.ok(result);
    }
}
