package com.nabang.studyroom.controller;

import com.nabang.studyroom.model.dto.StudyCreateRequestDto;
import com.nabang.studyroom.model.dto.StudyResponseDto;
import com.nabang.studyroom.model.service.StudyServiceImpl;
import lombok.RequiredArgsConstructor;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.util.List;

@RestController
@RequiredArgsConstructor
@RequestMapping("/spring/studyroom")
public class StudyRoomController {

    private final StudyServiceImpl studyServiceImpl;

    // 스터디룸 생성
    @PostMapping
    public ResponseEntity<StudyResponseDto> createStudy(@RequestBody StudyCreateRequestDto request) {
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
            @PathVariable Long id,
            @RequestParam Long userId  // 로그인 유저 ID를 프론트에서 넘겨줌
    ) {
        StudyResponseDto responseDto = studyServiceImpl.finishStudyRoom(id, userId);
        return ResponseEntity.ok(responseDto);
    }

    // 스터디룸 참여 (임시 버전: userId를 요청 파라미터로 전달)
    @PostMapping("/{roomId}/join")
    public ResponseEntity<String> joinStudyRoom(
            @PathVariable Long roomId,
            @RequestParam Long userId // Talend에서 전달 가능하게!
    ) {
        studyServiceImpl.joinStudyRoom(roomId, userId);
        return ResponseEntity.ok("스터디룸에 참여하였습니다.");
    }

}
