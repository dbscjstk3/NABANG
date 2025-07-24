package com.nabang.auth.controller;

import com.nabang.auth.dto.*;
import com.nabang.auth.service.AuthService;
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
    public ResponseEntity<MessageResponse> initiateSignup(@Valid @RequestBody SignupRequest signupRequest) {
        authService.initiateSignup(signupRequest);
        return ResponseEntity.status(HttpStatus.OK)
                .body(new MessageResponse("인증 코드가 이메일로 발송되었습니다. 이메일을 확인하여 인증을 완료해 주세요."));
    }

    /**
     * 회원가입 2단계: 인증 코드 확인 및 회원가입 완료
     */
    @PostMapping("/verify-signup")
    public ResponseEntity<MessageResponse> completeSignup(@Valid @RequestBody VerifyEmailRequest request) {
        try {
            authService.completeSignup(request.getEmail(), request.getCode());
            return ResponseEntity.ok(new MessageResponse("회원가입이 완료되었습니다. 로그인해 주세요."));
        } catch (IllegalArgumentException e) {
            return ResponseEntity.badRequest().body(new MessageResponse(e.getMessage()));
        }
    }
    
    /**
     * 인증 코드 재발송
     */
    @PostMapping("/resend-code")
    public ResponseEntity<MessageResponse> resendVerificationCode(@Valid @RequestBody BaseEmailRequest request) {
        try {
            authService.resendVerificationCode(request.getEmail());
            return ResponseEntity.ok(new MessageResponse("인증 코드가 재발송되었습니다. 이메일을 확인해 주세요."));
        } catch (IllegalArgumentException e) {
            return ResponseEntity.badRequest().body(new MessageResponse(e.getMessage()));
        }
    }

    /**
     * 로그인
     */
    @PostMapping("/login")
    public ResponseEntity<TokenDto> login(@Valid @RequestBody LoginRequest loginRequest) {
        TokenDto tokenDto = authService.login(loginRequest);
        return ResponseEntity.ok(tokenDto);
    }

    /**
     * 토큰 재발급
     */
    @PostMapping("/reissue")
    public ResponseEntity<TokenDto> reissue(@Valid @RequestBody RefreshTokenRequest request) {
        TokenDto tokenDto = authService.reissue(request.getRefreshToken());
        return ResponseEntity.ok(tokenDto);
    }
}