package com.nabang.userChallenge.controller;

import com.nabang.common.util.SecurityUtils;
import com.nabang.userChallenge.dto.UserChallengeDto;
import com.nabang.userChallenge.entity.UserChallenge;
import com.nabang.userChallenge.service.UserChallengeServiceImpl;
import lombok.RequiredArgsConstructor;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.util.List;
import java.util.stream.Collectors;

@RestController
@RequestMapping("/user-challenges")
@RequiredArgsConstructor
public class UserChallengeController {

    private final UserChallengeServiceImpl userChallengeService;

    @PostMapping("/complete/{challengeId}")
    public ResponseEntity<Void> complete(
            @PathVariable Long challengeId
    ){
        Long userId = SecurityUtils.getCurrentUserId();
        int score = userChallengeService.getScoreOf(challengeId);
        userChallengeService.completeChallenge(userId, challengeId, score);
        return ResponseEntity.ok().build();
    }

    @GetMapping("/list")
    public ResponseEntity<List<UserChallengeDto>> list() {
        Long userId = SecurityUtils.getCurrentUserId();
        List<UserChallenge> list = userChallengeService.getCompletedByUser(userId);
        List<UserChallengeDto> dto = list.stream()
                .map(uc -> new UserChallengeDto(uc.getChallengeId(), uc.getCompletedAt()))
                .collect(Collectors.toList());
        return ResponseEntity.ok(dto);
    }

}
