package com.nabang.auth.service;

import com.fasterxml.jackson.core.JsonProcessingException;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.nabang.auth.dto.SignupRequest;
import jakarta.mail.MessagingException;
import jakarta.transaction.Transactional;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.data.redis.RedisConnectionFailureException;
import org.springframework.data.redis.core.RedisTemplate;
import org.springframework.stereotype.Service;

import java.security.SecureRandom;
import java.util.concurrent.TimeUnit;

@Slf4j
@Service
@RequiredArgsConstructor
public class VerificationService {

    private final EmailService emailService;
    private final RedisTemplate<String, String> redisTemplate;
    private final ObjectMapper objectMapper;

    // 인증 코드 유효 시간 (분)
    private static final int CODE_EXPIRY_MINUTES = 20;
    // Redis 키 접두사 (회원가입 정보)
    private static final String VERIFICATION_PREFIX = "email:code:";

    private static final String SIGNUP_PREFIX = "email:signup:";
    // 인증 코드 길이
    private static final int CODE_LENGTH = 8;
    
    /**
     * 회원가입 요청 처리 및 인증 코드 발송
     */
    public void processSignupRequest(SignupRequest signupRequest) {
        try {
            // 랜덤 인증 코드 생성
            String verificationCode = generateRandomCode();
            
            try {
                // Redis에 인증 코드 저장
                String verificationKey = VERIFICATION_PREFIX + signupRequest.getEmail();
                redisTemplate.opsForValue().set(verificationKey, verificationCode, CODE_EXPIRY_MINUTES, TimeUnit.MINUTES);
                
                // Redis에 회원가입 정보 임시 저장
                String signupKey = SIGNUP_PREFIX + signupRequest.getEmail();
                redisTemplate.opsForValue().set(signupKey, convertToJson(signupRequest), CODE_EXPIRY_MINUTES, TimeUnit.MINUTES);
                
            } catch (RedisConnectionFailureException e) {
                log.error("Redis 연결 실패: {}", e.getMessage(), e);
                throw new RuntimeException("인증 서비스를 일시적으로 이용할 수 없습니다. 잠시 후 다시 시도해 주세요.");
            }
            
            // 이메일로 인증 코드 발송
            emailService.sendVerificationCode(signupRequest.getEmail(), "나방 서비스 회원가입 인증", verificationCode);
            
        } catch (MessagingException e) {
            log.error("인증 코드 이메일 발송 실패: ", e);
            throw new RuntimeException("인증 번호 이메일 발송에 실패했습니다.");
        } catch (JsonProcessingException e) {
            log.error("회원가입 정보 직렬화 실패: ", e);
            throw new RuntimeException("회원가입 처리 중 오류가 발생했습니다.");
        }
    }
    

    @Transactional
    public SignupRequest verifyCodeAndGetSignupData(String email, String code) {
        try {
            String verificationKey = VERIFICATION_PREFIX + email;
            String signupKey = SIGNUP_PREFIX + email;

            // 인증 코드 검증
            String savedCode = redisTemplate.opsForValue().get(verificationKey);

            if (savedCode == null || !savedCode.equals(code)) {
                return null;
            }

            // 회원가입 정보 조회
            String signupData = redisTemplate.opsForValue().get(signupKey);
            if (signupData == null) {
                return null;
            }

            // 인증 성공 시 Redis에서 데이터 삭제
            redisTemplate.delete(verificationKey);
            redisTemplate.delete(signupKey);

            // 회원가입 정보 반환
            return convertFromJson(signupData);

        } catch (RedisConnectionFailureException e) {
            log.error("Redis 연결 실패: ", e);
            throw new RuntimeException("인증 서비스를 일시적으로 이용할 수 없습니다. 잠시 후 다시 시도해 주세요.");
        } catch (JsonProcessingException e) {
            log.error("회원가입 정보 역직렬화 실패: ", e);
            throw new RuntimeException("회원가입 처리 중 오류가 발생했습니다.");
        }
    }

    /**
     * 인증 코드 재발송
     */
    @Transactional
    public void resendVerificationCode(String email) {
        try {
            // 회원가입 정보 존재 여부 확인
            String signupKey = VERIFICATION_PREFIX + email;
            String signupData = redisTemplate.opsForValue().get(signupKey);

            if (signupData == null) {
                throw new IllegalArgumentException("회원가입 요청이 존재하지 않습니다. 처음부터 다시 시도해 주세요.");
            }

            // 새로운 인증 코드 생성
            String verificationCode = generateRandomCode();

            // Redis에 인증 코드 저장 (기존 만료 시간 유지)
            String verificationKey = VERIFICATION_PREFIX + email;
            redisTemplate.opsForValue().set(verificationKey, verificationCode, CODE_EXPIRY_MINUTES, TimeUnit.MINUTES);

            // 이메일로 인증 코드 재발송
            emailService.sendVerificationCode(email, "나방 서비스 회원가입 인증 (재발송)", verificationCode);

        } catch (MessagingException e) {
            log.error("인증 코드 이메일 발송 실패: ", e);
            throw new RuntimeException("인증 번호 이메일 발송에 실패했습니다.");
        } catch (RedisConnectionFailureException e) {
            log.error("Redis 연결 실패: ", e);
            throw new RuntimeException("인증 서비스를 일시적으로 이용할 수 없습니다. 잠시 후 다시 시도해 주세요.");
        }
    }

    /**
     * 랜덤 인증 코드 생성
     */
    private String generateRandomCode() {
        String characters = "ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789";

        int groupSize = 4;

        StringBuilder builder = new StringBuilder();
        SecureRandom random = new SecureRandom();

        for (int i = 0; i < CODE_LENGTH; i++) {
            if (i > 0 && i % groupSize == 0) {
                builder.append("-"); // 그룹 사이에 공백 추가
            }

            int index = random.nextInt(characters.length());
            builder.append(characters.charAt(index));
        }

        return builder.toString();
    }
    
    /**
     * 객체를 JSON 문자열로 변환
     */
    private String convertToJson(Object object) throws JsonProcessingException {
        return objectMapper.writeValueAsString(object);
    }
    
    /**
     * JSON 문자열을 객체로 변환
     */
    private SignupRequest convertFromJson(String json) throws JsonProcessingException {
        if (json == null || json.trim().isEmpty()) {
            throw new IllegalArgumentException("JSON 문자열이 비어있거나 null입니다.");
        }
        return objectMapper.readValue(json, SignupRequest.class);
    }
}