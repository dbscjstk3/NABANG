package com.nabang.auth.dto;

import com.nabang.user.entity.Role;
import com.nabang.userTier.constant.Tier;
import lombok.*;

@Getter @Setter
@Builder
@AllArgsConstructor
@NoArgsConstructor
public class LoginResponse {

    private String accessToken;
    private String refreshToken;
    private Long userId;
    private String email;
    private String nickname;
    private Role role;
    
    // 유저 티어 정보 (optional)
    private Tier tier;
    private Integer exPoint;
}
