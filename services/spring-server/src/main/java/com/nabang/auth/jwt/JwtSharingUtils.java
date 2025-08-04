package com.nabang.auth.jwt;

import lombok.RequiredArgsConstructor;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Component;

/**
 * JWT 토큰을 다른 서버(FastAPI 등)와 공유하기 위한 유틸리티 클래스
 * 외부 서버에서 동일한 JWT 토큰을 검증할 수 있도록 필요한 정보를 제공
 */
@Component
@RequiredArgsConstructor
public class JwtSharingUtils {

    @Value("${spring.jwt.secret}")
    private String secretKey;

    private final JwtProvider jwtProvider;

    /**
     * 외부 서버와 공유할 JWT Secret Key 반환
     * 주의: 이 메서드는 보안이 중요한 환경에서는 사용하지 말 것
     *
     * @return JWT Secret Key
     */
    public String getSecretKey() {
        return secretKey;
    }

    /**
     * JWT 토큰의 유효성을 검증
     * 외부 서버에서 토큰 검증 결과를 확인할 때 사용
     *
     * @param token JWT 토큰
     * @return 토큰 유효성 여부
     */
    public boolean validateToken(String token) {
        return jwtProvider.validateToken(token);
    }

    /**
     * JWT 토큰에서 사용자 이메일 추출
     *
     * @param token JWT 토큰
     * @return 사용자 이메일
     */
    public String extractEmail(String token) {
        return jwtProvider.validateAndGetEmail(token);
    }

    /**
     * JWT 토큰에서 사용자 역할 추출
     *
     * @param token JWT 토큰
     * @return 사용자 역할
     */
    public String extractRole(String token) {
        return jwtProvider.extractRole(token).name();
    }

    /**
     * 토큰 만료 시간 정보 제공 (외부 서버 참고용)
     *
     * @return Access Token 만료 시간 (밀리초)
     */
    public long getAccessTokenExpirationTime() {
        return 1000L * 60 * 60; // 1시간 (JwtProvider와 동일)
    }

    /**
     * 외부 서버에서 사용할 JWT 설정 정보를 JSON 형태로 제공
     *
     * @return JWT 설정 정보
     */
    public String getJwtConfigForExternalServer() {
        return String.format("""
            {
                "algorithm": "HS256",
                "secret_key": "%s",
                "access_token_expiration": %d,
                "token_type": "Bearer",
                "subject_claim": "sub",
                "role_claim": "role"
            }
            """, secretKey, getAccessTokenExpirationTime());
    }
}
