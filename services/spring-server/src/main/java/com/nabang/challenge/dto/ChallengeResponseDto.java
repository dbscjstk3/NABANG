package com.nabang.challenge.dto;

import com.nabang.challenge.entity.Challenge;
import lombok.AllArgsConstructor;
import lombok.Builder;
import lombok.Getter;
import lombok.NoArgsConstructor;

import java.time.LocalDateTime;

@Getter
@NoArgsConstructor
@AllArgsConstructor
public class ChallengeResponseDto {

    private Long challengeId;

    private String title;

    private int requirements;

    private LocalDateTime startedAt;

    private LocalDateTime finishedAt;

    private int score;

    @Builder
    public ChallengeResponseDto (Challenge challenge) {
        this.challengeId = challenge.getChallengeId();
        this.title = challenge.getTitle();
        this.requirements = challenge.getRequirements();
        this.startedAt = challenge.getStartedAt();
        this.finishedAt = challenge.getFinishedAt();
        this.score = challenge.getScore();
    }

    public Challenge toEntity() {
        return Challenge.builder()
                .challengeId(this.challengeId)
                .title(this.title)
                .startedAt(this.startedAt)
                .finishedAt(this.finishedAt)
                .score(this.score)
                .build();
    }
}
