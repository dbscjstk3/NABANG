package com.nabang.challenge.controller;

import com.nabang.challenge.dto.ChallengeRequestDto;
import com.nabang.challenge.dto.ChallengeResponseDto;
import com.nabang.challenge.service.ChallengeServiceImpl;
import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.util.List;

@RestController
@RequestMapping("/spring/challenges")
@RequiredArgsConstructor
public class ChallengeController {

    private final ChallengeServiceImpl challengeService;

    @PostMapping("/create")
    public ResponseEntity<ChallengeResponseDto> createChallenge(
            @Valid @RequestBody ChallengeRequestDto challengeRequestDto
    ) {
        ChallengeResponseDto dto = challengeService.createChallenge(challengeRequestDto);
        return ResponseEntity.ok().build();
    }

    @GetMapping
    public ResponseEntity<List<ChallengeResponseDto>> getAliveAllChallenges() {
        List<ChallengeResponseDto> challengeResponseDtoList = challengeService.getAliveAllChallenges();
        return ResponseEntity.ok(challengeResponseDtoList);
    }

    @GetMapping("/expired")
    public ResponseEntity<List<ChallengeResponseDto>> getExpiredChallenges() {
        List<ChallengeResponseDto> challengeResponseDtoList = challengeService.getExpiredAllChallenges();
        return ResponseEntity.ok(challengeResponseDtoList);
    }

}
