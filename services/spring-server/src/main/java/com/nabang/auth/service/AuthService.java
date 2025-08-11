package com.nabang.auth.service;

import com.nabang.auth.dto.LoginRequest;
import com.nabang.auth.dto.SignupRequest;
import com.nabang.auth.dto.TokenDto;
import com.nabang.auth.entity.RefreshToken;
import com.nabang.auth.exception.*;
import com.nabang.auth.jwt.JwtProvider;
import com.nabang.auth.repository.RefreshTokenRepository;
import com.nabang.device.entity.UserDevice;
import com.nabang.device.repository.UserDeviceRepository;
import com.nabang.user.entity.Role;
import com.nabang.user.entity.User;
import com.nabang.user.repository.UserRepository;
import com.nabang.userTier.service.UserTierService;
import jakarta.transaction.Transactional;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.security.authentication.BadCredentialsException;
import org.springframework.security.core.userdetails.UsernameNotFoundException;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.stereotype.Service;

import java.time.LocalDateTime;

@Slf4j
@Service
@RequiredArgsConstructor
public class AuthService {

    private final UserRepository userRepository;
    private final RefreshTokenRepository refreshTokenRepository;
    private final PasswordEncoder passwordEncoder;
    private final JwtProvider jwtProvider;
    private final VerificationService verificationService;
    private final UserTierService userTierService;
    private final UserDeviceRepository userDeviceRepository;

    /**
     * 회원가입 1단계: 정보 제출 및 인증코드 발송
     */
    public void initiateSignup(SignupRequest signupRequest) {
        validateEmailNotExists(signupRequest.getEmail());
        validateNicknameNotExists(signupRequest.getNickname());

        log.info("회원가입 초기화 요청: {}", signupRequest.getEmail());
        verificationService.processSignupRequest(signupRequest);
    }
    
    /**
     * 회원가입 2단계: 인증 코드 확인 및 회원가입 완료
     */
    @Transactional
    public void completeSignup(String email, String code) {
        log.info("회원가입 완료 요청: {}", email);

        SignupRequest signupRequest = verificationService.verifyCodeAndGetSignupData(email, code);
        if (signupRequest == null) {
            throw new VerificationFailedException("유효하지 않은 인증 코드이거나 인증 시간이 만료되었습니다.");
        }

        // 최종 중복 검사 (동시성 문제 방지)
        validateEmailNotExists(signupRequest.getEmail());
        validateNicknameNotExists(signupRequest.getNickname());

        User user = createUser(signupRequest);
        userRepository.save(user);

        // 회원가입 완료 후 자동으로 토큰 발급
        TokenDto tokenDto = jwtProvider.generateTokens(email, user.getUserId(), user.getRole());
        saveOrUpdateRefreshToken(user.getUserId(), tokenDto.getRefreshToken());

        // 티어 생성
        userTierService.createDefaultTier(user.getUserId());

        // 기기 매핑 저장
        userDeviceRepository.save(
                UserDevice.builder()
                        .deviceId(signupRequest.getDeviceId())
                        .userId(user.getUserId())
                        .build()
        );

        log.info("회원가입 완료: {}", email);
    }
    
    /**
     * 인증 코드 재발송
     */
    public void resendVerificationCode(String email) {
        log.info("인증 코드 재발송 요청: {}", email);
        verificationService.resendVerificationCode(email);
    }

    /**
     * 로그인
     */
    @Transactional
    public TokenDto login(LoginRequest loginRequest) {
        String email = loginRequest.getEmail();
        log.info("로그인 시도: {}", email);

        User user = userRepository.findByEmail(email)
                .orElseThrow(() -> new UsernameNotFoundException("사용자를 찾을 수 없습니다."));

        if (!passwordEncoder.matches(loginRequest.getPassword(), user.getPassword())) {
            log.warn("로그인 실패 - 비밀번호 불일치: {}", email);
            throw new BadCredentialsException("비밀번호가 일치하지 않습니다.");
        }

        TokenDto tokenDto = jwtProvider.generateTokens(email, user.getUserId(), user.getRole());
        saveOrUpdateRefreshToken(user.getUserId(), tokenDto.getRefreshToken());

        log.info("로그인 성공: {}", email);
        return tokenDto;
    }

    /**
     * 로그아웃
     */
    @Transactional
    public void logout(String accessToken) {
        String email = jwtProvider.validateAndGetEmail(accessToken);
        log.info("로그아웃 요청: {}", email);

        User user = userRepository.findByEmail(email)
                .orElseThrow(() -> new UsernameNotFoundException("사용자를 찾을 수 없습니다."));

        refreshTokenRepository.findByUserId(user.getUserId())
                .ifPresent(refreshTokenRepository::delete);

        log.info("로그아웃 완료: {}", email);
    }

    /**
     * 토큰 재발급
     */
    @Transactional
    public TokenDto reissue(String refreshToken) {
        log.info("토큰 재발급 요청");

        if (!jwtProvider.validateToken(refreshToken)) {
            throw new InvalidTokenException("유효하지 않은 리프레시 토큰입니다.");
        }

        RefreshToken savedRefreshToken = refreshTokenRepository.findByToken(refreshToken)
                .orElseThrow(() -> new InvalidTokenException("유효하지 않은 리프레시 토큰입니다."));

        User user = userRepository.findById(savedRefreshToken.getUserId())
                .orElseThrow(() -> new UsernameNotFoundException("사용자를 찾을 수 없습니다."));

        TokenDto tokenDto = jwtProvider.generateTokens(user.getEmail(), user.getUserId(), user.getRole());

        savedRefreshToken.updateToken(tokenDto.getRefreshToken());
        refreshTokenRepository.save(savedRefreshToken);

        log.info("토큰 재발급 완료: {}", user.getEmail());
        return tokenDto;
    }

    // === Private Helper Methods ===

    private void validateEmailNotExists(String email) {
        if (userRepository.findByEmail(email).isPresent()) {
            throw new DuplicateEmailException("이미 사용 중인 이메일입니다.");
        }
    }

    private void validateNicknameNotExists(String nickname) {
        if (userRepository.findByNickname(nickname).isPresent()) {
            throw new DuplicateNicknameException("이미 사용 중인 닉네임입니다.");
        }
    }

    private User createUser(SignupRequest signupRequest) {
        return User.builder()
                .email(signupRequest.getEmail())
                .password(passwordEncoder.encode(signupRequest.getPassword()))
                .nickname(signupRequest.getNickname())
                .deviceId(signupRequest.getDeviceId())
                .role(Role.USER)
                .createdAt(LocalDateTime.now())
                .build();
    }

    private void saveOrUpdateRefreshToken(Long userId, String refreshToken) {
        RefreshToken token = refreshTokenRepository.findByUserId(userId)
                .map(entity -> {
                    entity.updateToken(refreshToken);
                    return entity;
                })
                .orElse(RefreshToken.builder()
                        .userId(userId)
                        .token(refreshToken)
                        .build());

        refreshTokenRepository.save(token);
    }
}
