package com.nabang.challenge.repository;

import com.nabang.challenge.entity.Challenge;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.stereotype.Repository;

import java.time.LocalDateTime;
import java.util.List;

@Repository
public interface ChallengeRepository extends JpaRepository<Challenge, Long> {
    // 현재 시점 사이에 진행 중인 챌린지 조회
    List<Challenge> findByStartedAtLessThanEqualAndFinishedAtGreaterThanEqual(LocalDateTime now1, LocalDateTime now2);

    // 오늘(03:00 ~ 다음 날 03:00) 사이에 이미 생성되었는지 체크
    boolean existsByStartedAtBetween(LocalDateTime start, LocalDateTime end);
}
