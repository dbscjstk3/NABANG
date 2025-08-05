package com.nabang.challenge.controller;

import com.nabang.challenge.dto.ChallengeResponseDto;
import com.nabang.challenge.service.ChallengeService;
import lombok.RequiredArgsConstructor;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.util.List;

@RestController
@RequestMapping("/challenges")
@RequiredArgsConstructor
public class ChallengeController {

    private final ChallengeService service;

    /**
     * 오늘 생성된(진행 중) 챌린지 전체 조회
     */
    @GetMapping("/today")
    public ResponseEntity<List<ChallengeResponseDto>> getToday() {
        List<ChallengeResponseDto> list = service.getTodayChallenges();
        return ResponseEntity.ok(list);
    }
}
