package com.nabang.studyroom.model.service;

import com.nabang.studyroom.model.dto.StudyCreateRequestDto;
import com.nabang.studyroom.model.dto.StudyResponseDto;
import com.nabang.studyroom.model.entity.Study;
import com.nabang.studyroom.model.repository.StudyRepository;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;

import java.time.LocalDateTime;
import java.util.List;
import java.util.stream.Collectors;

@Service
@RequiredArgsConstructor
public class StudyService {

    private final StudyRepository studyRepository;

    public Study createStudyRoom(StudyCreateRequestDto request) {
        return studyRepository.save(request.toEntity());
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


}
