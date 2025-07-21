package com.nabang.challenge.controller;

import com.nabang.challenge.dto.ChallengeRequestDto;
import com.nabang.challenge.dto.ChallengeResponseDto;
import com.nabang.challenge.service.ChallengeServiceImpl;
import lombok.RequiredArgsConstructor;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

@RestController
@RequestMapping("/challenge")
@RequiredArgsConstructor
public class ChallengeController {

    private final ChallengeServiceImpl challengeService;

    @PostMapping("/create")
    public ResponseEntity<ChallengeResponseDto> createChallenge(
            @RequestBody ChallengeRequestDto challengeRequestDto
    ) {
        ChallengeResponseDto dto = challengeService.createChallenge(challengeRequestDto);
        return ResponseEntity.ok().build();
    }
}
