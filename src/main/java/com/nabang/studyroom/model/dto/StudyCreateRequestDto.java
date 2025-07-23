package com.nabang.studyroom.model.dto;

import com.nabang.studyroom.model.entity.Study;
import lombok.*;

import java.time.LocalDateTime;

@Getter
@Setter
@NoArgsConstructor
@AllArgsConstructor
@Builder
public class StudyCreateRequestDto {
    private Integer maxParticipant;
    private String title;
    private Long creatorId;

    // DTO → Entity 변환 메서드
    public Study toEntity() {
        return Study.builder()
                .title(this.title)
                .maxParticipant(this.maxParticipant)
                .currentParticipant(0) // 생성 시 기본값
                .createdAt(LocalDateTime.now()) // 생성 시간
                .creatorId(this.creatorId) // 방장
                .build();
    }
}
