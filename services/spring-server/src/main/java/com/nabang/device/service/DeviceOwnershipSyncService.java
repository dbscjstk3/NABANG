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
    private final UserDeviceRepository userDeviceRepository;

    private String deviceOwnerKey(String deviceId) { return "dev:owner:" + deviceId; }
    private String userDeviceKey(Long userId) { return "user:device:" + userId;}

    /** 전체 초기 적재(운영/재시작 시) */
    @Transactional(readOnly = true)
    public void fullSyncAll() {
        List<UserDevice> all = userDeviceRepository.findAll();
        for (UserDevice ud : all) {
            writeOne(ud.getUserId(), ud.getDeviceId());
        }
    }

    /** 단건 쓰기(덮어쓰기) */
    public void writeOne(Long userId, String deviceId) {
        redis.opsForValue().set(deviceOwnerKey(deviceId), String.valueOf(userId));
        redis.opsForSet().add(userDeviceKey(userId), deviceId);
    }

    /** 바인딩(DB upsert + Redis 업데이트) */
    @Transactional
    public void bind(Long userId, String deviceId) {
        // DB upsert
        userDeviceRepository.findByDeviceId(deviceId).ifPresentOrElse(ud -> {
            ud.setUserId(userId);
            userDeviceRepository.save(ud);
        }, () -> userDeviceRepository.save(UserDevice.builder().deviceId(deviceId).userId(userId).build()));

        // Redis 반영
        writeOne(userId, deviceId);
    }

    /** 언바인딩(삭제 + Redis 정리) */
    @Transactional
    public void unbind(Long userId, String deviceId) {
        userDeviceRepository.findByDeviceId(deviceId).ifPresent(ud -> {
            userDeviceRepository.delete(ud);
            // Redis 정리
            redis.delete(deviceOwnerKey(deviceId));
            redis.opsForSet().remove(userDeviceKey(userId), deviceId);
        });
    }

    /** 유저 삭제 시: DB는 서비스에서 처리하고, 이 메서드는 Redis만 정리 */
    public void cleanupRedisForUser(Long userId, String deviceId) {
        if (deviceId == null) {
            // 그래도 user:devices:{userId} 세트는 지워주자 (유령키 방지)
            redis.delete(userDeviceKey(userId));
            return;
        }
        redis.delete(userDeviceKey(userId));
    }

    // 이벤트 리스너 (AFTER_COMMIT)
    @Async
    @TransactionalEventListener(phase = TransactionPhase.AFTER_COMMIT)
    public void onUserDeleted(UserDeletedEvent event) {
        cleanupRedisForUser(event.getUserId(), event.getDeviceId());
    }
}
