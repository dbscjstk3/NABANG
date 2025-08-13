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

    List<UserDevice> findAllByDeviceIdIn(Collection<String> deviceIds);

    // ★ 추가
    List<UserDevice> findAllByUserId(Long userId);

    // ★ 추가(선택) - 대량 삭제가 잦다면 유용
    void deleteAllByUserId(Long userId);
}

