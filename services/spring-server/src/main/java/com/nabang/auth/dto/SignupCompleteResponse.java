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

    public SignupCompleteResponse(String email, boolean signupCompleted) {
        this.email = email;
        this.signupCompleted = signupCompleted;
        this.status = signupCompleted ? "SUCCESS" : "FAILURE";
    }
}
