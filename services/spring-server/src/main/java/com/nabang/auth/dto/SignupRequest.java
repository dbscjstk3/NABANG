package com.nabang.auth.dto;

import jakarta.validation.constraints.Email;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Pattern;
import lombok.*;

@Getter @Setter
@NoArgsConstructor
@AllArgsConstructor
@Builder
public class SignupRequest extends BaseEmailRequest{
    @NotBlank(message = "비밀번호는 필수 입력값입니다.")
    @Pattern(regexp = "^(?=.*[A-Za-z])(?=.*\\d)(?=.*[@$!%*#?&])[A-Za-z\\d@$!%*#?&]{8,15}$",
            message = "비밀번호는 8~15자리이며 영문, 숫자, 특수문자를 포함해야 합니다")
    private String password;

    @NotBlank(message = "디바이스 ID는 필수 입력값입니다.")
    private String deviceId;

    @NotBlank(message = "닉네임은 필수 입력값입니다.")
    private String nickname;
}
