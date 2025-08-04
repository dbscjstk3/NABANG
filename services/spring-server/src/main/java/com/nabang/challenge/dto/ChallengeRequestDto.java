package com.nabang.challenge.dto;

import com.nabang.challenge.entity.Challenge;
import lombok.AllArgsConstructor;
import lombok.Getter;
import lombok.NoArgsConstructor;

import java.time.LocalDateTime;

@Getter
@NoArgsConstructor
@AllArgsConstructor
public class ChallengeRequestDto {
    private String title;

    private LocalDateTime startedAt;

    private LocalDateTime finishedAt;

    private int score;

    public Challenge toEntity(ChallengeRequestDto challengeRequestDto) {
        return Challenge.builder()
                .title(this.title)
                .startedAt(this.startedAt)
                .finishedAt(this.finishedAt)
                .score(this.score)
                .build();
    }
}
