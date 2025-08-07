package com.nabang.challenge.dto;

import com.nabang.challenge.entity.Challenge;
import lombok.*;

import java.time.LocalDateTime;

@Getter
@Setter
@NoArgsConstructor
@AllArgsConstructor
@Builder
public class ChallengeRequestDto {
    private String title;
    private int requirements;
    private LocalDateTime startedAt;
    private LocalDateTime finishedAt;
    private int score;

    public Challenge toEntity() {
        return Challenge.builder()
                .title(this.title)
                .requirements(this.requirements)
                .startedAt(this.startedAt)
                .finishedAt(this.finishedAt)
                .score(this.score)
                .build();
    }
}
