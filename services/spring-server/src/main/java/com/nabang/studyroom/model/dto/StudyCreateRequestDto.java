package com.nabang.studyroom.model.dto;

import com.fasterxml.jackson.annotation.JsonIgnore;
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

    @JsonIgnore
    private Long creatorId;

    public Study toEntity() {
        return Study.builder()
                .title(this.title)
                .maxParticipant(this.maxParticipant)
                .currentParticipant(0)
                .createdAt(LocalDateTime.now())
                .creatorId(this.creatorId)  // 내부에서만 사용
                .build();
    }
}
