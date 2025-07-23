package com.nabang.studyroom.model.entity;

import jakarta.persistence.*;
import lombok.*;

import java.time.LocalDateTime;

@Entity
@Table(name = "study")
@Getter
@Setter
@NoArgsConstructor
@AllArgsConstructor
@Builder
public class Study {
    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long roomId;

    @Column(nullable = false)
    private Integer maxParticipant;

    @Column(nullable = false, length = 30)
    private String title;

    @Column(nullable = false)
    private Integer currentParticipant;

    @Column(nullable = false)
    private LocalDateTime createdAt;

    private LocalDateTime finishedAt;

    @Column(name = "creator_id", nullable = false)
    private Long creatorId;

    public void finishStudy() {
        this.finishedAt = LocalDateTime.now();
    }
}
