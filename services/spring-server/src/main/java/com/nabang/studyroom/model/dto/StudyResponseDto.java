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
    private String hostNickname;

    // 기존 방식 (호스트 닉네임 없이)
    public static StudyResponseDto fromEntity(Study study) {
        return fromEntity(study, null); // 닉네임 없이 호출
    }

    // 새 방식
    public static StudyResponseDto fromEntity(Study study, String hostNickname) {
        String safeHost = (hostNickname == null || hostNickname.isBlank())
                ? "사용자"
                : hostNickname;
        return StudyResponseDto.builder()
                .roomId(study.getRoomId())
                .title(study.getTitle())
                .maxParticipant(study.getMaxParticipant())
                .currentParticipant(study.getCurrentParticipant())
                .createdAt(study.getCreatedAt())
                .hostNickname(safeHost)
                .build();
    }


}
