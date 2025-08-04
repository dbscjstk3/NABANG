package com.nabang.challenge.entity;

import jakarta.persistence.*;
import lombok.*;

import java.time.LocalDateTime;

@Entity
@Table(name = "challenge")
@Getter
@Builder
@NoArgsConstructor
@AllArgsConstructor
public class Challenge {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    @Column(name = "challenge_id")
    private Long challengeId;

    @Column(name = "title", nullable = false, updatable = false)
    private String title;

    @Column(name = "requirements", nullable = false, updatable = false)
    private int requirements;

    @Column(name = "started_at", nullable = false, updatable = false)
    private LocalDateTime startedAt;

    @Column(name = "finished_at", nullable = false, updatable = false)
    private LocalDateTime finishedAt;

    @Column(name = "score", nullable = false, updatable = false)
    private int score;

    public void setTitle(String title) {
        this.title = title;
    }

    public void setRequirements(int requirements) {
        this.requirements = requirements;
    }

    public void setStartedAt(LocalDateTime startedAt) {
        this.startedAt = startedAt;
    }

    public void setFinishedAt(LocalDateTime finishedAt) {
        this.finishedAt = finishedAt;
    }

    public void setScore(int score) {
        this.score = score;
    }
}
