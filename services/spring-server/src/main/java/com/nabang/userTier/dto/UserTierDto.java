package com.nabang.userTier.dto;

import com.nabang.userTier.constant.Tier;
import com.nabang.userTier.entity.UserTier;
import lombok.Builder;
import lombok.Getter;

@Getter
@Builder
public class UserTierDto {
    private Long userId;
    private String nickname;
    private Tier tier;
    private Integer pureStudyTime; // 분
    private Integer exPoint;

    public static UserTierDto toDto(UserTier ut) {
        return UserTierDto.builder()
                .userId(ut.getUserId())
                .tier(ut.getTier())
                .pureStudyTime(ut.getPureStudyTime())
                .exPoint(ut.getExPoint())
                .build();
    }
}