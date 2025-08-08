package com.nabang.studyroom.model.repository;

import com.nabang.studyroom.model.entity.StudyParticipant;
import com.nabang.studyroom.model.entity.StudyParticipantId;
import org.springframework.data.jpa.repository.JpaRepository;

import java.util.List;

public interface StudyParticipantRepository extends JpaRepository<StudyParticipant, StudyParticipantId> {
    boolean existsByRoomIdAndUserId(Long roomId, Long userId);
    List<StudyParticipant> findByRoomId(Long roomId);
}
