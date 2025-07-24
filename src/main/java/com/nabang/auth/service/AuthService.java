package com.nabang.auth.service;

import com.nabang.auth.dto.LoginRequest;
import com.nabang.auth.dto.SignupRequest;
import com.nabang.auth.dto.TokenDto;
import com.nabang.auth.entity.RefreshToken;
import com.nabang.auth.exception.InvalidTokenException;
import com.nabang.auth.jwt.JwtProvider;
import com.nabang.auth.repository.RefreshTokenRepository;
import com.nabang.user.entity.Role;
import com.nabang.user.entity.User;
import com.nabang.user.repository.UserRepository;
import jakarta.transaction.Transactional;
import lombok.RequiredArgsConstructor;
import org.springframework.security.authentication.BadCredentialsException;
import org.springframework.security.core.userdetails.UsernameNotFoundException;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.stereotype.Service;

import java.time.LocalDateTime;

@Service
@RequiredArgsConstructor
public class AuthService {

    private final UserRepository userRepository;
    private final RefreshTokenRepository refreshTokenRepository;
    private final PasswordEncoder passwordEncoder;
    private final JwtProvider jwtProvider;
    private final VerificationService verificationService;

    /**
     * 회원가입 1단계: 정보 제출 및 인증코드 발송
     */
    public void initiateSignup(SignupRequest signupRequest) {
        if (userRepository.findByEmail(signupRequest.getEmail()).isPresent()) {
            throw new IllegalArgumentException("이미 사용 중인 이메일입니다.");
        }

        if (userRepository.findByNickname(signupRequest.getNickname()).isPresent()) {
            throw new IllegalArgumentException("이미 사용 중인 닉네임입니다.");
        }

        // Redis에 임시 저장 및 인증 코드 발송
        verificationService.processSignupRequest(signupRequest);
    }
    
    /**
     * 회원가입 2단계: 인증 코드 확인 및 회원가입 완료
     */
    @Transactional
    public void completeSignup(String email, String code) {
        // 인증 코드 검증 및 회원가입 정보 조회
        SignupRequest signupRequest = verificationService.verifyCodeAndGetSignupData(email, code);
        
        if (signupRequest == null) {
            throw new IllegalArgumentException("유효하지 않은 인증 코드이거나 인증 시간이 만료되었습니다.");
        }
        
        // 마지막 확인 (동시에 다른 사람이 같은 이메일/닉네임으로 가입했을 경우 대비)
        if (userRepository.findByEmail(signupRequest.getEmail()).isPresent()) {
            throw new IllegalArgumentException("이미 사용 중인 이메일입니다.");
        }

        if (userRepository.findByNickname(signupRequest.getNickname()).isPresent()) {
            throw new IllegalArgumentException("이미 사용 중인 닉네임입니다.");
        }
        
        // 인증 완료된 사용자 생성 (이메일 인증 완료 상태로 저장)
        User user = User.builder()
                .email(signupRequest.getEmail())
                .password(passwordEncoder.encode(signupRequest.getPassword()))
                .nickname(signupRequest.getNickname())
                .role(Role.USER)
                .regDate(LocalDateTime.now())// 이미 인증 완료됨
                .build();

        userRepository.save(user);
    }
    
    /**
     * 인증 코드 재발송
     */
    public void resendVerificationCode(String email) {
        verificationService.resendVerificationCode(email);
    }

    //로그인
    @Transactional
    public TokenDto login(LoginRequest loginRequest) {
        User user = userRepository.findByEmail(loginRequest.getEmail())
                .orElseThrow(() -> new UsernameNotFoundException("사용자를 찾을 수 없습니다."));

        if (!passwordEncoder.matches(loginRequest.getPassword(), user.getPassword())) {
            throw new BadCredentialsException("비밀번호가 일치하지 않습니다.");
        }
        
        // 이메일 인증 체크 제거 (이미 인증된 사용자만 DB에 존재)

        TokenDto tokenDto = jwtProvider.generateTokens(loginRequest.getEmail(), user.getRole());

        RefreshToken refreshToken = refreshTokenRepository.findByUser(user)
                .map(entity -> {
                    entity.updateToken(tokenDto.getRefreshToken());
                    return entity;
                })
                .orElse(RefreshToken.builder()
                        .user(user)
                        .token(tokenDto.getRefreshToken())
                        .build());

        refreshTokenRepository.save(refreshToken);

        return tokenDto;
    }

    @Transactional
    public TokenDto reissue(String refreshToken) {
        RefreshToken savedRefreshToken = refreshTokenRepository.findByToken(refreshToken)
                .orElseThrow(() -> new InvalidTokenException("유효하지 않은 리프레시 토큰입니다."));

        String email = savedRefreshToken.getUser().getEmail();
        User user = savedRefreshToken.getUser();
        TokenDto tokenDto = jwtProvider.generateTokens(email, user.getRole());

        savedRefreshToken.updateToken(tokenDto.getRefreshToken());
        refreshTokenRepository.save(savedRefreshToken);

        return tokenDto;
    }
}