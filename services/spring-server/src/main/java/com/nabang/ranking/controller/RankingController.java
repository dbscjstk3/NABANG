package com.nabang.ranking.controller;

import com.nabang.ranking.dto.UserRankingDto;
import com.nabang.ranking.service.RankingService;
import lombok.RequiredArgsConstructor;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

import java.util.List;

@RestController
@RequestMapping("/ranking")
@RequiredArgsConstructor
public class RankingController {

    private final RankingService rankingService;

    @GetMapping("/study-time")
    public ResponseEntity<List<UserRankingDto>> getUserStudyTimeRanking(
            @RequestParam(name = "top_n", defaultValue = "10") int topN
    ) {
        return ResponseEntity.ok(rankingService.getUserStudyTimeRanking(topN));
    }
}
