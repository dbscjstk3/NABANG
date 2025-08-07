// src/main/java/com/nabang/challenge/controller/ChallengeController.java
package com.nabang.challenge.controller;

import com.nabang.challenge.dto.ChallengeProgressDto;
import com.nabang.challenge.dto.ChallengeResponseDto;
import com.nabang.challenge.service.ChallengeProgressService;
import com.nabang.challenge.service.ChallengeService;
import com.nabang.common.util.SecurityUtils;
import lombok.RequiredArgsConstructor;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.util.List;

@RestController
@RequestMapping("/challenges")
@RequiredArgsConstructor
public class ChallengeController {

    private final ChallengeProgressService progressService;

    /**
     * 오늘 챌린지 진행률 조회
     * @return
     */
    @GetMapping("/progress")
    public ResponseEntity<List<ChallengeProgressDto>> getProgress() {
        Long userId = SecurityUtils.getCurrentUserId();
        return ResponseEntity.ok(progressService.getTodayProgress(userId));
    }
}
