package com.nabang.auth.service;

import com.nabang.auth.dto.LoginRequest;
import com.nabang.auth.dto.SignupRequest;
import com.nabang.auth.dto.TokenDto;
import com.nabang.auth.entity.RefreshToken;
import com.nabang.auth.exception.InvalidTokenException;
import com.nabang.auth.jwt.JwtProvider;
import com.nabang.auth.repository.RefreshTokenRepository;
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

    @Transactional
    public TokenDto login(LoginRequest loginRequest) {
        User user = userRepository.findByEmail(loginRequest.getEmail())
                .orElseThrow(() -> new UsernameNotFoundException("사용자를 찾을 수 없습니다."));

        if (!passwordEncoder.matches(loginRequest.getPassword(), user.getPassword())) {
            throw new BadCredentialsException("비밀번호가 일치하지 않습니다.");
        }

        TokenDto tokenDto = jwtProvider.generateTokens(loginRequest.getEmail());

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
    public void register(SignupRequest signupRequest) {
        if (userRepository.findByEmail(signupRequest.getEmail()).isPresent()) {
            throw new IllegalArgumentException("이미 사용 중인 이메일입니다.");
        }

        User user = User.builder()
                .email(signupRequest.getEmail())
                .password(passwordEncoder.encode(signupRequest.getPassword()))
                .nickname(signupRequest.getNickname())
                .regDate(LocalDateTime.now())
                .build();

        userRepository.save(user);
    }

    @Transactional
    public TokenDto reissue(String refreshToken) {
        RefreshToken savedRefreshToken = refreshTokenRepository.findByToken(refreshToken)
                .orElseThrow(() -> new InvalidTokenException("유효하지 않은 리프레시 토큰입니다."));

        String email = savedRefreshToken.getUser().getEmail();
        TokenDto tokenDto = jwtProvider.generateTokens(email);

        savedRefreshToken.updateToken(tokenDto.getRefreshToken());
        refreshTokenRepository.save(savedRefreshToken);

        return tokenDto;
    }
}
