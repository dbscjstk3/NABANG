package com.nabang.device.service;

import com.nabang.device.entity.UserDevice;
import com.nabang.device.repository.UserDeviceRepository;

import com.nabang.user.event.UserDeletedEvent;
import lombok.RequiredArgsConstructor;
import org.springframework.data.redis.core.StringRedisTemplate;
import org.springframework.scheduling.annotation.Async;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.transaction.event.TransactionPhase;
import org.springframework.transaction.event.TransactionalEventListener;

import java.util.List;

@Service
@RequiredArgsConstructor
public class DeviceOwnershipSyncService {

    private final StringRedisTemplate redis;
    private final UserDeviceRepository repo;

    private String devOwnerKey(String deviceId) { return "dev:owner:" + deviceId; }
    private String userDevicesKey(Long userId)  { return "user:devices:" + userId; }

    @Transactional(readOnly = true)
    public void fullSyncAll() {
        List<UserDevice> all = repo.findAll();
        for (UserDevice ud : all) {
            writeOne(ud.getUserId(), ud.getDeviceId());
        }
    }

    public void writeOne(Long userId, String deviceId) {
        redis.opsForValue().set(devOwnerKey(deviceId), String.valueOf(userId));
        redis.opsForSet().add(userDevicesKey(userId), deviceId);
    }

    @Transactional
    public void bind(Long userId, String deviceId) {
        repo.findByDeviceId(deviceId).ifPresentOrElse(ud -> {
            ud.setUserId(userId);
            repo.save(ud);
        }, () -> repo.save(UserDevice.builder().deviceId(deviceId).userId(userId).build()));
        writeOne(userId, deviceId);
    }

    @Transactional
    public void unbind(Long userId, String deviceId) {
        repo.findByDeviceId(deviceId).ifPresent(ud -> {
            repo.delete(ud);
            // Redis 정리
            redis.delete(devOwnerKey(deviceId));
            redis.opsForSet().remove(userDevicesKey(userId), deviceId);
        });
    }

    // === 여기부터가 핵심 ===

    /** 유저 삭제 시: DB는 서비스에서 처리하고, 이 메서드는 Redis만 정리 */
    public void cleanupRedisForUser(Long userId, List<String> deviceIds) {
        if (deviceIds == null || deviceIds.isEmpty()) {
            // 그래도 user:devices:{userId} 세트는 지워주자 (유령키 방지)
            redis.delete(userDevicesKey(userId));
            return;
        }

        // (간단 루프) — 수량 많으면 executePipelined 로 교체
        for (String deviceId : deviceIds) {
            redis.delete(devOwnerKey(deviceId));
        }
        redis.opsForSet().remove(userDevicesKey(userId), deviceIds.toArray());
        // 혹은 그냥 세트 통째로 삭제
        // redis.delete(userDevicesKey(userId));
    }

    // 이벤트 리스너 (AFTER_COMMIT)
    @Async
    @TransactionalEventListener(phase = TransactionPhase.AFTER_COMMIT)
    public void onUserDeleted(UserDeletedEvent event) {
        cleanupRedisForUser(event.getUserId(), event.getDeviceIds());
    }
}
