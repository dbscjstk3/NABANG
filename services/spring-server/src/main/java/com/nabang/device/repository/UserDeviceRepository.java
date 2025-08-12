package com.nabang.device.repository;

import com.nabang.device.entity.UserDevice;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.stereotype.Repository;

import java.util.Collection;
import java.util.List;
import java.util.Optional;

@Repository
public interface UserDeviceRepository extends JpaRepository<UserDevice, String> {
    Optional<UserDevice> findByDeviceId(String deviceId);

    Optional<UserDevice> findByUserId(Long userId);

    List<UserDevice> findAllByUserId(Long userId);

    // ★ 배치 조회 (deviceId IN)
    List<UserDevice> findAllByDeviceIdIn(Collection<String> deviceIds);

    void deleteAllByUserId(Long userId);
}
