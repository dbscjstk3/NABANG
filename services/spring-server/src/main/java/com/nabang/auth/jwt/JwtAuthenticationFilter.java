package com.nabang.auth.jwt;

import com.nabang.auth.dto.CustomUserPrincipal;
import com.nabang.user.entity.Role;
import com.nabang.user.entity.User;
import com.nabang.user.repository.UserRepository;
import jakarta.servlet.FilterChain;
import jakarta.servlet.ServletException;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import lombok.RequiredArgsConstructor;
import org.springframework.lang.NonNull;
import org.springframework.security.authentication.UsernamePasswordAuthenticationToken;
import org.springframework.security.core.Authentication;
import org.springframework.security.core.context.SecurityContextHolder;
import org.springframework.util.StringUtils;
import org.springframework.web.filter.OncePerRequestFilter;

import java.io.IOException;

@RequiredArgsConstructor
public class JwtAuthenticationFilter extends OncePerRequestFilter {

    private final JwtProvider jwtProvider;
    private final UserRepository userRepository;

    @Override
    protected void doFilterInternal(@NonNull HttpServletRequest request, @NonNull HttpServletResponse response, @NonNull FilterChain filterChain) throws ServletException, IOException {

        final String requestURI = request.getRequestURI();
        System.out.println("=== JWT Filter processing: " + requestURI + " ===");

        final String token = extractToken(request);

        if (token == null || token.isBlank()) {
            filterChain.doFilter(request, response);
            return;
        }

        try {
            if (jwtProvider.validateToken(token)) {
                String email = jwtProvider.validateAndGetEmail(token);
                Authentication authentication = createAuthentication(email, request);
                SecurityContextHolder.getContext().setAuthentication(authentication);
            }
        } catch (Exception e) {
            response.setStatus(HttpServletResponse.SC_UNAUTHORIZED);
            return;
        }
        filterChain.doFilter(request, response);
    }

    @Override
    protected boolean shouldNotFilter(HttpServletRequest request) throws ServletException {
        String path = request.getServletPath(); // /api/spring 제거된 경로
        boolean skip = isPublicEndpoint(path);
        if (skip) {
            System.out.println("=== Skipping JWT filter for public endpoint: " + path + " ===");
        }
        return skip;
    }

    private boolean isPublicEndpoint(String path) {
        // 컨텍스트 경로(/api/spring) 제거된 servletPath 기준
        return path.startsWith("/auth/") ||
                path.equals("/auth") ||
                path.startsWith("/jwt-config") ||
                path.equals("/error") ||
                path.startsWith("/actuator/") ||
                path.equals("/");
    }


    private String extractToken(HttpServletRequest request) {
        String bearerToken = request.getHeader("Authorization");
        if (StringUtils.hasText(bearerToken) && bearerToken.startsWith("Bearer ")) {
            return bearerToken.substring(7);
        }
        return null;
    }

    private Authentication createAuthentication(String email, HttpServletRequest request) {
        String token = extractToken(request);
        Role role = jwtProvider.extractRole(token);
        Long userId = jwtProvider.extractUserId(token);

        // 데이터베이스에서 사용자 정보 조회
        User user = userRepository.findByUserId(userId)
                .orElseThrow(() -> new IllegalStateException("사용자를 찾을 수 없습니다."));

        CustomUserPrincipal userPrincipal = new CustomUserPrincipal(
                userId,
                user.getDeviceId(),
                email,
                "",
                user.getNickname(),
                role
        );
        return new UsernamePasswordAuthenticationToken(userPrincipal, "", userPrincipal.getAuthorities());
    }
}
