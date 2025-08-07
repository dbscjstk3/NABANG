package com.nabang.challenge.dto;

import com.nabang.challenge.entity.Challenge;
import lombok.Getter;

import java.time.LocalDateTime;

@Getter
public class ChallengeResponseDto {
    private Long challengeId;
    private String title;
    private int requirements;
    private LocalDateTime startedAt;
    private LocalDateTime finishedAt;
    private int score;

    public ChallengeResponseDto(Challenge c) {
        this.challengeId = c.getChallengeId();
        this.title       = c.getTitle();
        this.requirements= c.getRequirements();
        this.startedAt   = c.getStartedAt();
        this.finishedAt  = c.getFinishedAt();
        this.score       = c.getScore();
    }
}
