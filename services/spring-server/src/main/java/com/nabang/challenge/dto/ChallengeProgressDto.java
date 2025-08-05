package com.nabang.challenge.dto;

import lombok.AllArgsConstructor;
import lombok.Getter;

@Getter
@AllArgsConstructor
public class ChallengeProgressDto {

    private Long challengeId;
    private String title;
    private int requirements;
    private int progress;
    private boolean completed; // 달성 여부

}
