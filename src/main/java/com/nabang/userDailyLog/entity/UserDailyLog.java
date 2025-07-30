package com.nabang.userDailyLog.entity;

import jakarta.persistence.*;
import lombok.AllArgsConstructor;
import lombok.Builder;
import lombok.Getter;
import lombok.NoArgsConstructor;

import java.time.LocalDate;
import java.time.LocalDateTime;

@Getter
@NoArgsConstructor
@AllArgsConstructor
@Builder
@Entity
@Table(name = "user_daily_log", uniqueConstraints = @UniqueConstraint(columnNames = {"user_id", "log_date"}),
                indexes = {
                    @Index(name = "idx_log_date", columnList = "log_date"),
                    @Index(name = "idx_user_id", columnList = "user_id")
                })
public class UserDailyLog {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @Column(name="user_id", nullable = false, updatable = false)
    private Long userId;

    @Column(name="log_date", nullable = false, updatable = false)
    private LocalDate logDate;

    @Column(name="avg_concentration")
    private Double avgConcentration;

    @Column(name="pure_study_time")
    private int pureStudyTime;

    @Column(name="createdAt", nullable = false, updatable = false)
    private LocalDateTime createdAt;

    @Column(name="updated_at")
    private LocalDateTime updatedAt;

    @PrePersist
    public void OnCreate() {
        createdAt = LocalDateTime.now();
        updatedAt = createdAt;
    }

    @PreUpdate
    public void OnUpdate() {
        updatedAt = LocalDateTime.now();
    }
}
