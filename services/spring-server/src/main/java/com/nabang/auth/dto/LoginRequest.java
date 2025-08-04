package com.nabang.auth.dto;

import lombok.*;

@AllArgsConstructor
@NoArgsConstructor
@Getter @Setter
@Builder
public class LoginRequest extends BaseEmailRequest{
    private String password;
}
