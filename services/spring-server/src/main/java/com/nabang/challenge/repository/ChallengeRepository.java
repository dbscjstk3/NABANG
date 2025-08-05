package com.nabang.challenge.repository;

import com.nabang.challenge.entity.Challenge;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.stereotype.Repository;

import java.time.LocalDateTime;
import java.util.List;

@Repository
public interface ChallengeRepository extends JpaRepository<Challenge, Long> {

    List<Challenge> findByStartedAtBetween(LocalDateTime start, LocalDateTime end);
    boolean existsByStartedAtBetween(LocalDateTime start, LocalDateTime end);
}
