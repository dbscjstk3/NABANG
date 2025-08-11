package com.nabang.device.service;

import com.nabang.device.entity.UserDevice;

public interface DeviceMappingService {
    // 사용자 id로 연결된 deviceId 조회
    String getDeviceIdForUser(Long userId);

    // deviceId로 연결된 사용자 Id 조회
    Long getUserIdForDevice(String deviceId);

    // UserDevice 저장
    UserDevice createDeviceUserMapping(Long userId, String deviceId);
}
