package com.nabang.userChallenge.controller;

import com.nabang.userChallenge.service.UserChallengeServiceImpl;
import lombok.RequiredArgsConstructor;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/user-challenges")
@RequiredArgsConstructor
public class UserChallengeController {

    private final UserChallengeServiceImpl userChallengeService;

//    @PostMapping("/complete/{challengeId}")
//    public ResponseEntity<>
}
