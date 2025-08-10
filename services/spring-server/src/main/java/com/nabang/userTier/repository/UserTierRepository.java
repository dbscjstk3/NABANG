package com.nabang.userTier.repository;

import com.nabang.userTier.entity.UserTier;
import org.springframework.data.jpa.repository.JpaRepository;

import java.util.Collection;
import java.util.List;
import java.util.Optional;

public interface UserTierRepository extends JpaRepository<UserTier, Long> {

    Optional<UserTier> findByUserId(Long userId);

    // ★ 배치 조회 (userId IN)
    List<UserTier> findByUserIdIn(Collection<Long> userIds);
}
