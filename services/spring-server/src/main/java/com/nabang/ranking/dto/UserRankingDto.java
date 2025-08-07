package com.nabang.ranking.dto;

import com.nabang.userTier.constant.Tier;
import lombok.AllArgsConstructor;
import lombok.Builder;
import lombok.Getter;
import lombok.NoArgsConstructor;

@NoArgsConstructor
@AllArgsConstructor
@Getter
@Builder
public class UserRankingDto {
    private String nickname;
    private double pureStudyTime;
    private Tier tier;
}
