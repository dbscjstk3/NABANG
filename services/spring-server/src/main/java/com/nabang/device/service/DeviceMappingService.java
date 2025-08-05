package com.nabang.device.service;

public interface DeviceMappingService {
    // 사용자 id로 연결된 deviceId 조회
    Long getDeviceIdForUser(Long userId);
}
