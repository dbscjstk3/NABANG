package com.nabang.auth.dto;

import lombok.AllArgsConstructor;
import lombok.Getter;
import lombok.NoArgsConstructor;

@Getter
@NoArgsConstructor
@AllArgsConstructor
public class SignupCompleteResponse {

    private String email;
    private boolean signupCompleted;
    private String status;
    private String accessToken;
    private String refreshToken;

    public SignupCompleteResponse(String email, boolean signupCompleted) {
        this.email = email;
        this.signupCompleted = signupCompleted;
        this.status = signupCompleted ? "SUCCESS" : "FAILURE";
    }

    public SignupCompleteResponse(String email, boolean signupCompleted, String accessToken, String refreshToken) {
        this.email = email;
        this.signupCompleted = signupCompleted;
        this.status = signupCompleted ? "SUCCESS" : "FAILURE";
        this.accessToken = accessToken;
        this.refreshToken = refreshToken;
    }
}
