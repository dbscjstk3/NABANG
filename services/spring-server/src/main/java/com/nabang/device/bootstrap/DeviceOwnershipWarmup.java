package com.nabang.device.bootstrap;

import com.nabang.device.service.DeviceOwnershipSyncService;
import lombok.RequiredArgsConstructor;
import org.springframework.boot.ApplicationRunner;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;

@Configuration
@RequiredArgsConstructor
public class DeviceOwnershipWarmup {
    private final DeviceOwnershipSyncService sync;

    @Bean
    ApplicationRunner deviceOwnershipWarmupRunner() {
        return args -> {
            sync.fullSyncAll(); // 재시작 시 Redis 보정
        };
    }
}