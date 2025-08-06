package com.nabang.common.util;

import com.nabang.auth.dto.CustomUserPrincipal;
import com.nabang.user.entity.Role;
import com.nabang.user.entity.User;
import com.nabang.user.repository.UserRepository;
import lombok.RequiredArgsConstructor;
import org.springframework.security.core.Authentication;
import org.springframework.security.core.context.SecurityContextHolder;
import org.springframework.stereotype.Component;

/**
 * Spring Security 인증 정보를 쉽게 사용할 수 있도록 도와주는 유틸리티 클래스
 */
@Component
@RequiredArgsConstructor
public class SecurityUtils {
    
    private final UserRepository userRepository;

    /**
     * 현재 로그인한 사용자의 userId를 반환
     * @return 현재 로그인한 사용자의 userId
     * @throws IllegalStateException 인증된 사용자가 없거나 CustomUserPrincipal이 아닌 경우
     */
    public static Long getCurrentUserId() {
        Authentication authentication = SecurityContextHolder.getContext().getAuthentication();
        if (authentication != null && authentication.getPrincipal() instanceof CustomUserPrincipal) {
            return ((CustomUserPrincipal) authentication.getPrincipal()).getUserId();
        }
        throw new IllegalStateException("인증된 사용자가 없습니다");
    }
    
    /**
     * 현재 로그인한 사용자의 이메일을 반환
     * @return 현재 로그인한 사용자의 이메일
     * @throws IllegalStateException 인증된 사용자가 없는 경우
     */
    public static String getCurrentUserEmail() {
        Authentication authentication = SecurityContextHolder.getContext().getAuthentication();
        if (authentication != null && authentication.getPrincipal() instanceof CustomUserPrincipal) {
            return ((CustomUserPrincipal) authentication.getPrincipal()).getEmail();
        }
        throw new IllegalStateException("인증된 사용자가 없습니다");
    }

    /**
     * 현재 로그인한 사용자의 역할(Role)을 반환
     * @return 현재 로그인한 사용자의 Role
     * @throws IllegalStateException 인증된 사용자가 없거나 CustomUserPrincipal이 아닌 경우
     */
    public static Role getCurrentUserRole() {
        Authentication authentication = SecurityContextHolder.getContext().getAuthentication();
        if (authentication != null && authentication.getPrincipal() instanceof CustomUserPrincipal) {
            return ((CustomUserPrincipal) authentication.getPrincipal()).getRole();
        }
        throw new IllegalStateException("인증된 사용자가 없습니다");
    }
    
    /**
     * 현재 로그인한 사용자의 CustomUserPrincipal 객체를 반환
     * @return CustomUserPrincipal 객체
     * @throws IllegalStateException 인증된 사용자가 없거나 CustomUserPrincipal이 아닌 경우
     */
    public static CustomUserPrincipal getCurrentUserPrincipal() {
        Authentication authentication = SecurityContextHolder.getContext().getAuthentication();
        if (authentication != null && authentication.getPrincipal() instanceof CustomUserPrincipal) {
            return (CustomUserPrincipal) authentication.getPrincipal();
        }
        throw new IllegalStateException("인증된 사용자가 없습니다");
    }

    /**
     * 현재 로그인한 사용자의 닉네임을 반환
     * @return 현재 로그인한 사용자의 닉네임
     * @throws IllegalStateException 인증된 사용자가 없거나 CustomUserPrincipal이 아닌 경우
     */
    public static String getCurrentUserNickname() {
        Authentication authentication = SecurityContextHolder.getContext().getAuthentication();
        if (authentication != null && authentication.getPrincipal() instanceof CustomUserPrincipal) {
            return ((CustomUserPrincipal) authentication.getPrincipal()).getNickname();
        }
        throw new IllegalStateException("인증된 사용자가 없습니다");
    }

    /**
     * 현재 로그인한 사용자의 deviceId를 데이터베이스에서 조회하여 반환
     * @return 현재 로그인한 사용자의 deviceId
     * @throws IllegalStateException 인증된 사용자가 없거나 사용자를 찾을 수 없는 경우
     */
    public String getCurrentUserDeviceId() {
        Authentication authentication = SecurityContextHolder.getContext().getAuthentication();
        if (authentication != null && authentication.getPrincipal() instanceof CustomUserPrincipal) {
            return ((CustomUserPrincipal) authentication.getPrincipal()).getDeviceId();
        }
        throw new IllegalStateException("인증된 사용자가 없습니다");
    }

    /**
     * 현재 사용자가 인증되어 있는지 확인
     * @return 인증 여부
     */
    public static boolean isAuthenticated() {
        Authentication authentication = SecurityContextHolder.getContext().getAuthentication();
        return authentication != null && 
               authentication.isAuthenticated() && 
               authentication.getPrincipal() instanceof CustomUserPrincipal;
    }
}