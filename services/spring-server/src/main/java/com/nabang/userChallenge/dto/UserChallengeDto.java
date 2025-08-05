package com.nabang.userChallenge.dto;

import lombok.AllArgsConstructor;
import lombok.Getter;

import java.time.LocalDateTime;

@Getter
@AllArgsConstructor
public class UserChallengeDto {
    private Long challengeId;
    private LocalDateTime completedAt;
}
