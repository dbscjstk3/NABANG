package com.nabang.userChallenge.repository;

import com.nabang.userChallenge.entity.UserChallenge;
import org.springframework.data.jpa.repository.JpaRepository;

import java.util.List;

public interface UserChallengeRepository extends JpaRepository<UserChallenge, Long> {
    // 특정 유저가 완료한 챌린지 목록 조회
    List<UserChallenge> findByUserId(Long id);

    // 특정 유저가 특정 챌린지를 이미 완료했는지 여부 확인
    boolean existsByUserIdAndChallengeId(Long userId, Long challengeId);
}
