package com.nabang.studyroom.model.entity;

import jakarta.persistence.*;
import lombok.*;

@Entity
@Table(name = "study_participant")
@IdClass(StudyParticipantId.class)
@Getter
@NoArgsConstructor(access = AccessLevel.PROTECTED)
@AllArgsConstructor
@Builder
public class StudyParticipant {

    @Id
    private Long roomId;

    @Id
    private Long userId;

}