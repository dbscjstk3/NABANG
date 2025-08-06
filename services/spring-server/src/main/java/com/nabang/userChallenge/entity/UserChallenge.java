package com.nabang.userChallenge.entity;

import jakarta.persistence.*;
import lombok.*;

import java.time.LocalDateTime;

@Entity
@Table(name = "user_challenge",
    uniqueConstraints = @UniqueConstraint(
            name = "uk_user_challenge_ids", columnNames = {"user_id", "challenge_id"}
    ))
@NoArgsConstructor(access = AccessLevel.PROTECTED)
@AllArgsConstructor
@Builder
@Getter
public class UserChallenge {
    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    @Column(name = "user_challenge_id")
    private Long id;

    @Column(name = "user_id", nullable = false, updatable = false)
    private Long userId;

    @Column(name = "challenge_id", nullable = false, updatable = false)
    private Long challengeId;

    @Column(name = "completed_at", nullable = false, updatable = false)
    private LocalDateTime completedAt;
}
