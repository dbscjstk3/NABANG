package com.nabang.auth.dto;

import lombok.AllArgsConstructor;
import lombok.Getter;
import lombok.NoArgsConstructor;

@Getter
@NoArgsConstructor
@AllArgsConstructor
public class ResendCodeResponse {
    private String email;
    private boolean codeSent;
    private String status;

    public ResendCodeResponse(String email, boolean codeSent) {
        this.email = email;
        this.codeSent = codeSent;
        this.status = codeSent ? "SENT" : "FAILED";
    }
}
