package com.nabang.userTier.controller;

import com.nabang.common.dto.ApiResponse;
import com.nabang.common.util.SecurityUtils;
import com.nabang.user.repository.UserRepository;
import com.nabang.userTier.constant.Tier;
import com.nabang.userTier.dto.AddMinutesRequest;
import com.nabang.userTier.dto.UserTierDto;
import com.nabang.userTier.entity.UserTier;
import com.nabang.userTier.repository.UserTierRepository;
import com.nabang.userTier.service.UserTierService;
import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.time.Instant;
import java.time.ZoneOffset;
import java.time.ZonedDateTime;
import java.time.format.DateTimeFormatter;

@Slf4j
@RestController
@RequestMapping("/tier")
@RequiredArgsConstructor
public class UserTierController {

    private final UserRepository userRepository;
    private final UserTierRepository userTierRepository;
    private final UserTierService userTierService;

    private String currentUtcMinuteIso() {
        // 2025-08-09T02:31:00Z 형식(초=00)으로 반올림
        ZonedDateTime z = Instant.now().atZone(ZoneOffset.UTC)
                .withSecond(0).withNano(0);
        return z.format(DateTimeFormatter.ISO_INSTANT);
    }

    private UserTier ensureUserTier(Long userId) {
        return userTierRepository.findById(userId).orElseGet(() -> {
            UserTier created = UserTier.builder()
                    .userId(userId)
                    .tier(Tier.EGG)
                    .pureStudyTime(0)
                    .exPoint(0)
                    .build();
            return userTierRepository.save(created);
        });
    }

    // === APIs ===

    /** 내 티어 조회 */
    @GetMapping("/me")
    public ResponseEntity<ApiResponse<UserTierDto>> getMyTier() {
        Long userId = SecurityUtils.getCurrentUserId();
        UserTier ut = ensureUserTier(userId);

        return ResponseEntity.ok(
                ApiResponse.success("내 티어 조회 성공", UserTierDto.toDto(ut))
        );
    }

    /** 특정 유저 티어 조회 (관리자나 내부 호출용 — 필요 시 Security에 권한 체크 추가) */
    @GetMapping("/{userId}")
    public ResponseEntity<ApiResponse<UserTierDto>> getUserTier() {
        Long userId = SecurityUtils.getCurrentUserId();
        UserTier ut = userTierRepository.findById(userId)
                .orElseGet(() -> ensureUserTier(userId));
        return ResponseEntity.ok(
                ApiResponse.success("유저 티어 조회 성공", UserTierDto.toDto(ut))
        );
    }

    /**
     * [테스트/운영보조용] 분 단위 누적(멱등).
     * 실제 운영은 Redis 스트림 컨슈머가 호출하므로, 이건 수동 검증/백오피스용.
     */
    @PostMapping("/me/add-minutes")
    public ResponseEntity<ApiResponse<Void>> addMyMinutesIdempotent(
            @Valid @RequestBody AddMinutesRequest req) {

        Long userId = SecurityUtils.getCurrentUserId();
        String minuteTs = (req.getMinuteTs() == null || req.getMinuteTs().isBlank())
                ? currentUtcMinuteIso()
                : req.getMinuteTs();

        userTierService.addStudyMinutesIdempotent(userId, req.getDeltaMinutes(), minuteTs);
        return ResponseEntity.ok(ApiResponse.success("분 누적(멱등) 반영 완료", null));
    }

}