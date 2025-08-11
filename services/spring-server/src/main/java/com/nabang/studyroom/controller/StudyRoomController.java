package com.nabang.studyroom.controller;

import com.nabang.common.util.SecurityUtils;
import com.nabang.device.service.DeviceMappingServiceImpl;
import com.nabang.studyroom.model.dto.*;
import com.nabang.studyroom.model.service.StudyServiceImpl;
import lombok.RequiredArgsConstructor;
import org.springframework.http.ResponseEntity;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.security.core.userdetails.UserDetails;
import org.springframework.web.bind.annotation.*;

import java.util.List;
import java.util.Map;

@RestController
@RequiredArgsConstructor
@RequestMapping("/studyroom")
public class StudyRoomController {

    private final StudyServiceImpl studyServiceImpl;

    // 스터디룸 생성
    @PostMapping
    public ResponseEntity<StudyResponseDto> createStudy(@RequestBody StudyCreateRequestDto request) {
        Long currentUserId = SecurityUtils.getCurrentUserId();
        request.setCreatorId(currentUserId); // DTO에 직접 설정
        StudyResponseDto response = studyServiceImpl.createStudyRoom(request);
        return ResponseEntity.ok(response);
    }


    // 스터디룸 조회 및 검색
    @GetMapping
    public ResponseEntity<List<StudyResponseDto>> getStudyRooms(
            @RequestParam(value = "keyword", required = false) String keyword
    ) {
        List<StudyResponseDto> responseList;

        if (keyword == null || keyword.isBlank()) {
            // 검색어 없으면 전체 목록
            responseList = studyServiceImpl.getAllStudyRooms();
        } else {
            // 검색어 있으면 해당 키워드 포함된 제목만
            responseList = studyServiceImpl.searchStudyByKeyword(keyword);
        }

        return ResponseEntity.ok(responseList);
    }



    // 스터디 종료
    @PatchMapping("/{roomId}/finish")
    public ResponseEntity<StudyResponseDto> finishStudy(
            @PathVariable Long roomId
    ) {
        Long userId = SecurityUtils.getCurrentUserId();
        StudyResponseDto responseDto = studyServiceImpl.finishStudyRoom(roomId, userId);
        return ResponseEntity.ok(responseDto);
    }

    // 스터디룸 참여
    @PostMapping("/{roomId}/join")
    public ResponseEntity<String> joinStudyRoom(@PathVariable Long roomId) {
        Long userId = SecurityUtils.getCurrentUserId();
        studyServiceImpl.joinStudyRoom(roomId, userId);
        return ResponseEntity.ok("스터디룸에 참여하였습니다.");
    }

    // 스터디비디오룸 입장(조회)
    @GetMapping("/{roomId}")
    public ResponseEntity<StudyResponseDto> getStudyRoomById(@PathVariable Long roomId) {
        StudyResponseDto response = studyServiceImpl.getStudyRoomById(roomId);
        return ResponseEntity.ok(response);
    }


    // 스터디비디오룸 나가기
    @DeleteMapping("/{roomId}/leave")
    public ResponseEntity<String> leaveStudyRoom(@PathVariable Long roomId) {
        Long userId = SecurityUtils.getCurrentUserId();
        studyServiceImpl.leaveStudyRoom(roomId, userId);
        return ResponseEntity.ok("스터디룸에서 성공적으로 나갔습니다.");
    }

    // 집중도 기능
    @PostMapping("/{roomId}/participants/focus")
    public ResponseEntity<FocusResponseDto> getFocusScores(
            @PathVariable Long roomId,
            @RequestBody FocusRequestDto request,
            @AuthenticationPrincipal UserDetails userDetails
    ) {
        Long userId = SecurityUtils.getCurrentUserId();
        FocusResponseDto response = studyServiceImpl.getFocusScores(roomId, userId, request);
        return ResponseEntity.ok(response);
    }

    // 스터디룸 참여자 목록 조회
    @GetMapping("/{roomId}/participants")
    public ResponseEntity<List<ParticipantDto>> getStudyRoomParticipants(@PathVariable Long roomId) {
        List<ParticipantDto> participants = studyServiceImpl.getStudyRoomParticipants(roomId);
        return ResponseEntity.ok(participants);
    }

}
