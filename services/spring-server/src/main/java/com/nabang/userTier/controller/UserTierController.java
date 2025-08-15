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

    private final UserTierRepository userTierRepository;

    /** 내 티어 조회 */
    @GetMapping("/me")
    public ResponseEntity<ApiResponse<UserTierDto>> getMyTier() {
        Long userId = SecurityUtils.getCurrentUserId();
        UserTier ut = ensureUserTier(userId);

        return ResponseEntity.ok(
                ApiResponse.success("내 티어 조회 성공", UserTierDto.toDto(ut))
        );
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

}