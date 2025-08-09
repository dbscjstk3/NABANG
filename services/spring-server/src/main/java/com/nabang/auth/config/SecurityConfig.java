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

import java.util.List;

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
                .cors(cors -> cors.configurationSource(corsConfigurationSource()))
                .authorizeHttpRequests(auth -> auth
                        .requestMatchers(CorsUtils::isPreFlightRequest).permitAll()
                        .requestMatchers("/error").permitAll()
                        .requestMatchers(
                                "/api/spring/auth/**",
                                "/api/spring/auth",
                                "/api/spring/error",
                                "/api/spring/auth/validate-token",
                                "/api/spring/auth/jwt-config",
                                "/api/spring/ws-chat"
                        ).permitAll()
                    .requestMatchers("/api/spring/test/**").hasRole("USER")
                    .requestMatchers("/api/spring/admin/**").hasRole("ADMIN")
                    .requestMatchers("/api/spring/user/**").hasRole("USER")
                    .requestMatchers("/api/spring/challenges/**").hasRole("USER")
                    .requestMatchers("/spi/spring/studyroom/**").hasRole("USER")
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

    // 단일 CORS 설정 소스: allowCredentials(true) + 명시적 오리진 목록
    @Bean
    public CorsConfigurationSource corsConfigurationSource() {
        CorsConfiguration configuration = new CorsConfiguration();

        // 자격 증명 사용 시 오리진 와일드카드(*) 불가 → 정확한 오리진만 허용
        configuration.setAllowCredentials(true);
        configuration.setAllowedOrigins(List.of(
                "http://i13a101.p.ssafy.io/api/spring",
                "https://i13a101.p.ssafy.io",
                "http://localhost:5173",
                "http://localhost:3000"
        ));

        // 허용 메서드/헤더
        configuration.setAllowedMethods(List.of("GET","POST","PUT","DELETE","PATCH","OPTIONS"));
        configuration.setAllowedHeaders(List.of("*"));

        // 브라우저에서 읽을 수 있도록 노출할 헤더(필요 시 추가)
        configuration.setExposedHeaders(List.of("Authorization", "Content-Type"));

        configuration.setMaxAge(3600L);

        UrlBasedCorsConfigurationSource source = new UrlBasedCorsConfigurationSource();
        source.registerCorsConfiguration("/**", configuration);
        return source;
    }
}
