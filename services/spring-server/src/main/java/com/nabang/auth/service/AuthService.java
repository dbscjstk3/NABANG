package com.nabang.auth.service;

import com.nabang.auth.dto.LoginRequest;
import com.nabang.auth.dto.LoginResponse;
import com.nabang.auth.dto.SignupRequest;
import com.nabang.auth.dto.TokenDto;
import com.nabang.auth.entity.RefreshToken;
import com.nabang.auth.exception.*;
import com.nabang.auth.jwt.JwtProvider;
import com.nabang.auth.repository.RefreshTokenRepository;
import com.nabang.device.service.DeviceMappingService;
import com.nabang.user.entity.Role;
import com.nabang.user.entity.User;
import com.nabang.user.repository.UserRepository;
import com.nabang.userTier.service.UserTierService;
import com.nabang.userTier.repository.UserTierRepository;
import com.nabang.userTier.entity.UserTier;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.security.authentication.BadCredentialsException;
import org.springframework.security.core.userdetails.UsernameNotFoundException;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.time.LocalDateTime;
import java.util.Optional;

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
    private final UserTierRepository userTierRepository;
    private final DeviceMappingService deviceMappingService;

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
    public TokenDto completeSignup(String email, String code) {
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

        // 티어 자동 생성
        userTierService.createDefaultTier(user.getUserId());

        // 디바이스 저장
        deviceMappingService.createDeviceUserMapping(user.getUserId(), signupRequest.getDeviceId());

        log.info("회원가입 완료: {}", email);
        return tokenDto;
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
    public LoginResponse login(LoginRequest loginRequest) {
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

        // 유저 티어 정보 조회
        UserTier userTier = userTierRepository.findByUserId(user.getUserId()).orElse(null);

        LoginResponse.LoginResponseBuilder responseBuilder = LoginResponse.builder()
                .accessToken(tokenDto.getAccessToken())
                .refreshToken(tokenDto.getRefreshToken())
                .userId(user.getUserId())
                .email(user.getEmail())
                .nickname(user.getNickname())
                .role(user.getRole());

        // 티어 정보가 있으면 추가
        if (userTier != null) {
            responseBuilder
                    .tier(userTier.getTier())
                    .exPoint(userTier.getExPoint());
        }

        return responseBuilder.build();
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

        log.info("로그아웃 시도 - userId: {}, email: {}", user.getUserId(), user.getEmail());

        // 삭제 전에 Refresh Token 존재 여부 확인
        Optional<RefreshToken> existingToken = refreshTokenRepository.findByUserId(user.getUserId());
        if (existingToken.isPresent()) {
            log.info("삭제 대상 Refresh Token 발견 - userId: {}, tokenId: {}",
                    user.getUserId(), existingToken.get().getId());
        } else {
            log.warn("삭제할 Refresh Token이 존재하지 않음 - userId: {}", user.getUserId());
        }

        // Refresh Token 삭제 - deleteByUserId 사용
        try {
            refreshTokenRepository.deleteByUserId(user.getUserId());
            log.info("Refresh Token 삭제 완료");
        } catch (Exception e) {
            log.error("Refresh Token 삭제 중 오류 발생: userId={}, error={}", user.getUserId(), e.getMessage(), e);
            throw new RuntimeException("로그아웃 처리 중 오류가 발생했습니다.", e);
        }

        // 삭제 후 검증
        Optional<RefreshToken> verifyToken = refreshTokenRepository.findByUserId(user.getUserId());
        if (verifyToken.isEmpty()) {
            log.info("Refresh Token 삭제 검증 성공 - userId: {}", user.getUserId());
        } else {
            log.error("Refresh Token 삭제 검증 실패 - userId: {}, 여전히 토큰이 존재함", user.getUserId());
        }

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
        log.info("Refresh Token 저장/업데이트 시작 - userId: {}", userId);

        RefreshToken token = refreshTokenRepository.findByUserId(userId)
                .map(entity -> {
                    log.info("기존 Refresh Token 업데이트 - userId: {}, tokenId: {}", userId, entity.getId());
                    entity.updateToken(refreshToken);
                    return entity;
                })
                .orElse(RefreshToken.builder()
                        .userId(userId)
                        .token(refreshToken)
                        .build());

        RefreshToken savedToken = refreshTokenRepository.save(token);
        log.info("Refresh Token 저장 완료 - userId: {}, tokenId: {}", userId, savedToken.getId());
    }
}