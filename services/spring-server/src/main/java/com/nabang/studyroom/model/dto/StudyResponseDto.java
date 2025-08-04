package com.nabang.studyroom.model.dto;

import com.nabang.studyroom.model.entity.Study;
import lombok.AllArgsConstructor;
import lombok.Builder;
import lombok.Getter;
import lombok.NoArgsConstructor;

import java.time.LocalDateTime;

@Getter
@Builder
@NoArgsConstructor
@AllArgsConstructor
public class StudyResponseDto {
    private Long roomId;
    private String title;
    private int maxParticipant;
    private int currentParticipant;
    private LocalDateTime createdAt;

    public static StudyResponseDto fromEntity(Study study) {
        return StudyResponseDto.builder()
                .roomId(study.getRoomId())
                .title(study.getTitle())
                .maxParticipant(study.getMaxParticipant())
                .currentParticipant(study.getCurrentParticipant())
                .createdAt(study.getCreatedAt())
                .build();
    }

}
