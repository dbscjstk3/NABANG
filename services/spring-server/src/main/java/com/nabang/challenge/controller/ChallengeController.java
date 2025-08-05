// src/main/java/com/nabang/challenge/controller/ChallengeController.java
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

    /** 지금(현재 시점) 진행 중인 챌린지 조회 */
    @GetMapping("/today")
    public ResponseEntity<List<ChallengeResponseDto>> getToday() {
        return ResponseEntity.ok(service.getActiveChallenges());
    }
}
