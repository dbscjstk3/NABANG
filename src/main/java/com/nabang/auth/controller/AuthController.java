package com.nabang.auth.controller;

import com.nabang.auth.dto.*;
import com.nabang.auth.service.AuthService;
import com.nabang.auth.exception.InvalidAuthorizationHeaderException;
import com.nabang.common.dto.ApiResponse;
import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;


@RestController
@RequestMapping("/api/auth")
@RequiredArgsConstructor
public class AuthController {

    private final AuthService authService;

    /**
     * 회원가입 1단계: 정보 제출 및 인증코드 발송
     */
    @PostMapping("/signup")
    public ResponseEntity<ApiResponse<SignupResponse>> initiateSignup(
            @Valid @RequestBody SignupRequest signupRequest) {
        authService.initiateSignup(signupRequest);
        SignupResponse data = new SignupResponse(signupRequest.getEmail(), true);
        return ResponseEntity.status(HttpStatus.CREATED)
                .body(ApiResponse.success("인증 코드가 발송되었습니다.", data));
    }

    /**
     * 회원가입 2단계: 인증 코드 확인 및 회원가입 완료
     */
    @PostMapping("/verify-signup")
    public ResponseEntity<ApiResponse<SignupCompleteResponse>> completeSignup(
            @Valid @RequestBody VerifyEmailRequest request) {
        authService.completeSignup(request.getEmail(), request.getCode());
        SignupCompleteResponse data = new SignupCompleteResponse(request.getEmail(), true);
        return ResponseEntity.status(HttpStatus.CREATED)
                .body(ApiResponse.success("회원가입이 완료되었습니다.", data));
    }

    /**
     * 인증 코드 재발송
     */
    @PostMapping("/resend-code")
    public ResponseEntity<ApiResponse<ResendCodeResponse>> resendVerificationCode(
            @Valid @RequestBody BaseEmailRequest request) {
        authService.resendVerificationCode(request.getEmail());
        ResendCodeResponse data = new ResendCodeResponse(request.getEmail(), true);
        return ResponseEntity.ok(ApiResponse.success("인증 코드가 재발송되었습니다.", data));
    }

    /**
     * 로그인
     */
    @PostMapping("/login")
    public ResponseEntity<ApiResponse<TokenDto>> login(@Valid @RequestBody LoginRequest loginRequest) {
        TokenDto tokenDto = authService.login(loginRequest);
        return ResponseEntity.ok(ApiResponse.success("로그인 성공", tokenDto));
    }

    /**
     * 로그아웃
     */
    @PostMapping("/logout")
    public ResponseEntity<ApiResponse<Void>> logout(@RequestHeader("Authorization") String authorizationHeader) {
        String token = extractTokenFromHeader(authorizationHeader);
        authService.logout(token);
        return ResponseEntity.ok(ApiResponse.success("로그아웃 성공", null));
    }

    /**
     * 토큰 재발급
     */
    @PostMapping("/reissue")
    public ResponseEntity<ApiResponse<TokenDto>> reissue(@Valid @RequestBody RefreshTokenRequest request) {
        TokenDto tokenDto = authService.reissue(request.getRefreshToken());
        return ResponseEntity.ok(ApiResponse.success("토큰이 재발급되었습니다.", tokenDto));
    }

    /**
     * Authorization 헤더에서 토큰 추출
     */
    private String extractTokenFromHeader(String authorizationHeader) {
        if (authorizationHeader == null || !authorizationHeader.startsWith("Bearer ")) {
            throw new InvalidAuthorizationHeaderException("유효하지 않은 Authorization 헤더입니다.");
        }
        return authorizationHeader.substring(7); // "Bearer " 제거
    }
}