package com.nabang.auth.dto;

import com.nabang.user.entity.Role;
import lombok.Getter;
import org.springframework.security.core.GrantedAuthority;
import org.springframework.security.core.authority.SimpleGrantedAuthority;
import org.springframework.security.core.userdetails.UserDetails;

import java.util.Collection;
import java.util.Collections;

/**
 * JWT 인증에서 사용할 사용자 정보를 담는 CustomUserPrincipal 클래스
 * UserDetails를 구현하여 Spring Security와 통합
 */
@Getter
public class CustomUserPrincipal implements UserDetails {
    
    private final Long userId;
    private final String deviceId;
    private final String email;
    private final String password;
    private final String nickname;
    private final Role role;
    
    public CustomUserPrincipal(Long userId, String deviceId, String email, String password, String nickname, Role role) {
        this.userId = userId;
        this.deviceId = deviceId;
        this.email = email;
        this.password = password;
        this.nickname = nickname;
        this.role = role;
    }
    
    @Override
    public Collection<? extends GrantedAuthority> getAuthorities() {
        return Collections.singletonList(new SimpleGrantedAuthority("ROLE_" + role.name()));
    }
    
    @Override
    public String getPassword() {
        return password;
    }
    
    @Override
    public String getUsername() {
        return email;
    }
    
    @Override
    public boolean isAccountNonExpired() {
        return true;
    }
    
    @Override
    public boolean isAccountNonLocked() {
        return true;
    }
    
    @Override
    public boolean isCredentialsNonExpired() {
        return true;
    }
    
    @Override
    public boolean isEnabled() {
        return true;
    }
}