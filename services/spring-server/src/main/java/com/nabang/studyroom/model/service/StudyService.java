package com.nabang.studyroom.model.service;

import com.nabang.studyroom.model.dto.StudyCreateRequestDto;
import com.nabang.studyroom.model.dto.StudyResponseDto;

import java.util.List;

public interface StudyService {

    // 스터디룸 생성
    StudyResponseDto createStudyRoom(StudyCreateRequestDto requestDto);

    // 전체 스터디룸 조회
    List<StudyResponseDto> getAllStudyRooms();

    // 키워드 기반 검색
    List<StudyResponseDto> searchStudyByKeyword(String keyword);

    // 스터디 종료 처리
    StudyResponseDto finishStudyRoom(Long roomId, Long requestUserId);

    // 스터디룸 참여
    void joinStudyRoom(Long roomId, Long userId);

    // 스터디 나가기
    void leaveStudyRoom(Long roomId, Long userId);

    // 스터디비디오룸 입장(조회)
    StudyResponseDto getStudyRoomById(Long roomId);

}