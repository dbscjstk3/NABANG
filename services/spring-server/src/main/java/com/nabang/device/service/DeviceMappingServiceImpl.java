package com.nabang.device.service;

import com.nabang.device.repository.UserDeviceRepository;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;

@Service
@RequiredArgsConstructor
public class DeviceMappingServiceImpl implements DeviceMappingService {

    private final UserDeviceRepository userDeviceRepository;

    @Override
    public Long getDeviceIdForUser(Long userId) {
        return 0L;
    }
}
