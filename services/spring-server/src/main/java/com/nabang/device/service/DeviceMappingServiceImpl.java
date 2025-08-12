package com.nabang.device.service;

import com.nabang.device.entity.UserDevice;
import com.nabang.device.repository.UserDeviceRepository;
import jakarta.persistence.EntityNotFoundException;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;

@Service
@RequiredArgsConstructor
public class DeviceMappingServiceImpl implements DeviceMappingService {

    private final UserDeviceRepository userDeviceRepository;
    private final DeviceOwnershipSyncService syncService;

    @Override
    public String getDeviceIdForUser(Long userId) {
        UserDevice ud = userDeviceRepository
                .findByUserId(userId)
                .orElseThrow(() -> new EntityNotFoundException("userId로 deviceId 찾기 실패:" + userId));
        return ud.getDeviceId();
    }

    @Override
    public Long getUserIdForDevice(String deviceId) {
        UserDevice ud = userDeviceRepository
                .findByDeviceId(deviceId)
                .orElseThrow(() -> new EntityNotFoundException("deviceId로 userId 찾기 실패: " + deviceId));
        return ud.getUserId();
    }

    @Override
    public UserDevice createDeviceUserMapping(Long userId, String deviceId) {
        UserDevice saved = userDeviceRepository.save(
                UserDevice.builder().deviceId(deviceId).userId(userId).build()
        );
        // Redis 동기화
        syncService.writeOne(userId, deviceId);
        return saved;
    }
}
