package com.nabang.userTier.dto;

import jakarta.validation.constraints.Min;
import jakarta.validation.constraints.NotNull;
import lombok.Getter;
import lombok.Setter;

@Getter
@Setter
public class AddMinutesRequest {
    @NotNull @Min(1)
    private Integer deltaMinutes;   // 추가할 분(양수)

    // 멱등키로 쓸 UTC 분 키(예: 2025-08-09T02:31:00Z). 없으면 서버가 현재 UTC 분으로 생성
    private String minuteTs;
}