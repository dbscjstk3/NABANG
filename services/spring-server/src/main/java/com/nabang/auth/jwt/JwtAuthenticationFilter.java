package com.nabang.auth.jwt;

import com.nabang.auth.dto.CustomUserPrincipal;
import com.nabang.user.entity.Role;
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

    @Override
    protected void doFilterInternal(@NonNull HttpServletRequest request, @NonNull HttpServletResponse response, @NonNull FilterChain filterChain) throws ServletException, IOException {

        String requestURI = request.getRequestURI();
        System.out.println("=== JWT Filter processing: " + requestURI + " ===");

        // 인증이 필요없는 public 엔드포인트는 JWT 필터 건너뛰기
        if (isPublicEndpoint(requestURI)) {
            System.out.println("=== Skipping JWT filter for public endpoint ===");
            filterChain.doFilter(request, response);
            return;
        }

        String token = extractToken(request);

        if (token != null && jwtProvider.validateToken(token)) {
            String email = jwtProvider.validateAndGetEmail(token);
            Authentication authentication = createAuthentication(email, request);
            SecurityContextHolder.getContext().setAuthentication(authentication);
        }

        filterChain.doFilter(request, response);
    }

    private boolean isPublicEndpoint(String requestURI) {
        return requestURI.startsWith("/auth/") ||
                requestURI.startsWith("/jwt-config") ||
                requestURI.startsWith("/validate-token") ||
                requestURI.equals("/") ||
                requestURI.startsWith("/actuator/");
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

        CustomUserPrincipal userPrincipal = new CustomUserPrincipal(userId, "", email, "", "", role);
        return new UsernamePasswordAuthenticationToken(userPrincipal, "", userPrincipal.getAuthorities());
    }
}
