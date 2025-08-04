package com.nabang.auth.dto;

import jakarta.validation.constraints.NotBlank;
import lombok.Getter;

@Getter
public class VerifyEmailRequest extends BaseEmailRequest{

    @NotBlank(message = "인증 코드 입력은 필수입니다.")
    private String code;
}
