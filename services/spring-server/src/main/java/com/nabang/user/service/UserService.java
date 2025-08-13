package com.nabang.user.service;

import com.nabang.device.entity.UserDevice;
import com.nabang.device.repository.UserDeviceRepository;
import com.nabang.user.event.UserDeletedEvent;
import com.nabang.user.repository.UserRepository;
import lombok.RequiredArgsConstructor;
import org.springframework.context.ApplicationEventPublisher;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.util.List;


@Service
@RequiredArgsConstructor
public class UserService {

    private final UserRepository userRepo;
    private final UserDeviceRepository userDeviceRepo;
    private final ApplicationEventPublisher eventPublisher;

    @Transactional
    public void deleteUser(Long userId) {
        // 1) 삭제 대상 디바이스 목록 확보
        List<UserDevice> devices = userDeviceRepo.findAllByUserId(userId);
        List<String> deviceIds = devices.stream()
                .map(UserDevice::getDeviceId)
                .toList();

        // 2) DB 삭제 (관계 먼저 정리)
        if (!devices.isEmpty()) {
            // 옵션1: 레포지토리 메서드 사용
            // userDeviceRepo.deleteAllByUserId(userId);
            // 옵션2: 조회한 리스트로 일괄삭제
            userDeviceRepo.deleteAllInBatch(devices);
        }
        userRepo.deleteById(userId);

        // 3) 이벤트 발행(커밋 후 Redis 정리)
        eventPublisher.publishEvent(new UserDeletedEvent(userId, deviceIds));
    }
}
