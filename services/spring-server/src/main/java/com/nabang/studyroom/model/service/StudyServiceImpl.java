package com.nabang.studyroom.model.service;

import com.nabang.studyroom.model.dto.StudyCreateRequestDto;
import com.nabang.studyroom.model.dto.StudyResponseDto;
import com.nabang.studyroom.model.entity.Study;
import com.nabang.studyroom.model.entity.StudyParticipant;
import com.nabang.studyroom.model.repository.StudyParticipantRepository;
import com.nabang.studyroom.model.repository.StudyRepository;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;

import java.util.List;
import java.util.stream.Collectors;

@Service
@RequiredArgsConstructor
public class StudyServiceImpl implements  StudyService {

    private final StudyRepository studyRepository;
    private final StudyParticipantRepository studyParticipantRepository;

    public StudyResponseDto createStudyRoom(StudyCreateRequestDto requestDto) {
        Study study = requestDto.toEntity();
        Study savedStudy = studyRepository.save(study);
        return StudyResponseDto.fromEntity(savedStudy);
    }


    public List<StudyResponseDto> getAllStudyRooms() {
        List<Study> studies = studyRepository.findAll();
        return studies.stream()
                .map(StudyResponseDto::fromEntity)
                .collect(Collectors.toList());
    }

    public List<StudyResponseDto> searchStudyByKeyword(String keyword) {
        List<Study> results = studyRepository.findByTitleContainingIgnoreCase(keyword);
        return results.stream()
                .map(StudyResponseDto::fromEntity)
                .collect(Collectors.toList());
    }


    public StudyResponseDto finishStudyRoom(Long roomId, Long requestUserId) {
        Study study = studyRepository.findById(roomId)
                .orElseThrow(() -> new IllegalArgumentException("해당 스터디룸이 없습니다."));

        if (!study.getCreatorId().equals(requestUserId)) {
            throw new SecurityException("스터디 종료 권한이 없습니다.");
        }

        study.finishStudy(); // finishedAt = now
        Study updated = studyRepository.save(study);

        return StudyResponseDto.fromEntity(updated);
    }

    @Override
    public void joinStudyRoom(Long roomId, Long userId) {
        Study study = studyRepository.findById(roomId)
                .orElseThrow(() -> new IllegalArgumentException("해당 스터디룸이 없습니다."));

        boolean alreadyJoined = studyParticipantRepository.existsByRoomIdAndUserId(roomId, userId);
        if (alreadyJoined) {
            throw new IllegalStateException("이미 참여한 사용자입니다.");
        }

        StudyParticipant participant = StudyParticipant.builder()
                .roomId(roomId)
                .userId(userId)
                .build();

        studyParticipantRepository.save(participant);
    }


}
