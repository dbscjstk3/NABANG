package com.nabang.auth.config;

import com.nabang.auth.jwt.JwtAuthenticationFilter;
import com.nabang.auth.jwt.JwtProvider;
import com.nabang.auth.service.CustomUserDetailsService;
import lombok.RequiredArgsConstructor;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.http.HttpMethod;
import org.springframework.security.config.Customizer;
import org.springframework.security.config.annotation.web.builders.HttpSecurity;
import org.springframework.security.config.annotation.web.configuration.EnableWebSecurity;
import org.springframework.security.config.annotation.web.configurers.AbstractHttpConfigurer;
import org.springframework.security.config.http.SessionCreationPolicy;
import org.springframework.security.crypto.bcrypt.BCryptPasswordEncoder;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.security.web.AuthenticationEntryPoint;
import org.springframework.security.web.SecurityFilterChain;
import org.springframework.security.web.authentication.UsernamePasswordAuthenticationFilter;
import org.springframework.web.cors.CorsConfiguration;
import org.springframework.web.cors.CorsConfigurationSource;
import org.springframework.web.cors.CorsUtils;
import org.springframework.web.cors.UrlBasedCorsConfigurationSource;

@Configuration
@EnableWebSecurity
@RequiredArgsConstructor
public class SecurityConfig {

    private final JwtProvider jwtProvider;
    private final CustomUserDetailsService customUserDetailsService;

    @Bean
    public PasswordEncoder passwordEncoder() {
        return new BCryptPasswordEncoder();
    }

    @Bean
    public AuthenticationEntryPoint customAuthenticationEntryPoint() {
        return new CustomAuthenticationEntryPoint();
    }

    @Bean
    public SecurityFilterChain filterChain(HttpSecurity http) throws Exception {
        http
                .csrf(AbstractHttpConfigurer::disable)    // ← 이 한 줄이 POST 403을 막아 주는 핵심
                .sessionManagement(sm -> sm.sessionCreationPolicy(SessionCreationPolicy.STATELESS))
                .cors(cors -> {
                    CorsConfiguration config = new CorsConfiguration();
                    config.addAllowedMethod("*");
                    config.addAllowedHeader("*");
                    config.addAllowedOrigin("*");
                    config.setAllowCredentials(false);
                    config.addAllowedOrigin("http://i13a101.p.ssafy.io");

                    UrlBasedCorsConfigurationSource source = new UrlBasedCorsConfigurationSource();
                    source.registerCorsConfiguration("/**", config);

                    cors.configurationSource(source);
                })
                .authorizeHttpRequests(auth -> auth
                        .requestMatchers("/error").permitAll()
                        .requestMatchers(
                        "/api/spring/auth/**",
                        "/api/spring/auth",
                        "/api/spring/error",
                        "/api/spring/auth/validate-token"
                        ).permitAll()
                    .requestMatchers(CorsUtils::isPreFlightRequest).permitAll()
                    .requestMatchers("/auth/**").permitAll()
                    .requestMatchers("/auth/jwt-config").permitAll() // JWT 설정 정보 공유용
                    .requestMatchers("/ws-chat/**").permitAll() // WebSocket 엔드포인트 허용 추가
                    .requestMatchers("/test/**").hasRole("USER")
                    .requestMatchers("/admin/**").hasRole("ADMIN")
                    .requestMatchers("/user/**").hasRole("USER")
                    .requestMatchers("/challenges/**").hasRole("USER")
                    .requestMatchers("/studyroom/**").hasRole("USER")
                    .anyRequest().authenticated()
                )
                .exceptionHandling(ex -> ex
                        .authenticationEntryPoint(customAuthenticationEntryPoint())
                )
                .userDetailsService(customUserDetailsService)
                .addFilterBefore(new JwtAuthenticationFilter(jwtProvider),
                        UsernamePasswordAuthenticationFilter.class);

        return http.build();

    }

    @Bean
    public CorsConfigurationSource corsConfigurationSource() {
        CorsConfiguration configuration = new CorsConfiguration();

        // 헤더 허용
        configuration.addAllowedHeader("*");
        configuration.setAllowCredentials(true);

        // 노출 헤더
        configuration.addExposedHeader("Authorization");
        configuration.addExposedHeader("Content-Type");

        // Preflight 캐시 시간
        configuration.setMaxAge(3600L);

        // nginx를 통해 오는 요청들만 허용
        configuration.addAllowedOrigin("http://i13a101.p.ssafy.io"); // 메인 도메인
        configuration.addAllowedOrigin("https://i13a101.p.ssafy.io"); // HTTPS도 대비
        // 로컬 개발환경 (필요한 경우만)
        configuration.addAllowedOrigin("http://localhost:5173"); // 프론트엔드 dev server
        configuration.addAllowedOrigin("http://localhost:3000"); // 추가 dev server

        // HTTP 메서드 허용
        configuration.addAllowedMethod("GET");
        configuration.addAllowedMethod("POST");
        configuration.addAllowedMethod("PUT");
        configuration.addAllowedMethod("DELETE");
        configuration.addAllowedMethod("OPTIONS");
        configuration.addAllowedMethod("PATCH");

        UrlBasedCorsConfigurationSource source = new UrlBasedCorsConfigurationSource();
        source.registerCorsConfiguration("/**", configuration);
        return source;
    }
}
