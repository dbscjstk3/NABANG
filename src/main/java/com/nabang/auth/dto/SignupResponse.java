package com.nabang.auth.dto;

import lombok.AllArgsConstructor;
import lombok.Getter;
import lombok.NoArgsConstructor;

@Getter
@NoArgsConstructor
@AllArgsConstructor
public class SignupResponse {

    private String email;
    private boolean verificationSent;

    public SignupResponse(String email) {
        this.email = email;
        this.verificationSent = false; // 기본값으로 false 설정
    }
}
