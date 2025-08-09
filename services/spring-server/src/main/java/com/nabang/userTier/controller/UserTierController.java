package com.nabang.userTier.controller;

import com.nabang.common.dto.ApiResponse;
import com.nabang.common.util.SecurityUtils;
import com.nabang.userTier.entity.UserTier;
import com.nabang.userTier.service.UserTierService;
import jakarta.validation.constraints.Min;
import lombok.RequiredArgsConstructor;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

@RestController
@RequiredArgsConstructor
@RequestMapping("/user-tier")
public class UserTierController {

    private final UserTierService userTierService;

    @GetMapping("/")
    public ResponseEntity<ApiResponse<UserTier>> get() {
        Long userId = SecurityUtils.getCurrentUserId();
        return ResponseEntity.ok(ApiResponse.success("OK", userTierService.getUserTier(userId)));
    }

    @PostMapping("/exp")
    public ResponseEntity<ApiResponse<UserTier>> addExp(
            @RequestParam @Min(1) int delta) {
        Long userId = SecurityUtils.getCurrentUserId();
        return ResponseEntity.ok(ApiResponse.success("EXP updated",
                userTierService.addExp(userId, delta)));
    }

    @PostMapping("/study-minutes")
    public ResponseEntity<ApiResponse<UserTier>> addStudyMinutes(@RequestParam @Min(1) int minutes) {
        Long userId = SecurityUtils.getCurrentUserId();
        return ResponseEntity.ok(ApiResponse.success("Study minutes updated",
                userTierService.addStudyMinutes(userId, minutes)));
    }
}
