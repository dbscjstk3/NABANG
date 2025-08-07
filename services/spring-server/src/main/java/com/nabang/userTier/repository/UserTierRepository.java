package com.nabang.userTier.repository;

import com.nabang.userTier.entity.UserTier;
import org.springframework.data.jpa.repository.JpaRepository;

import java.util.Optional;

public interface UserTierRepository extends JpaRepository<UserTier, Integer> {

    Optional<UserTier> findByUserId(Long userId);
}
