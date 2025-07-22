package com.nabang.studyroom.controller;

import com.nabang.studyroom.model.dto.StudyCreateRequestDto;
import com.nabang.studyroom.model.dto.StudyResponseDto;
import com.nabang.studyroom.model.entity.Study;
import com.nabang.studyroom.model.service.StudyService;
import lombok.RequiredArgsConstructor;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.util.List;

@RestController
@RequiredArgsConstructor
@RequestMapping("/api/studyroom")
public class StudyRoomController {

    private final StudyService studyService;

    // 스터디룸 생성
    @PostMapping
    public ResponseEntity<Study> createStudy(@RequestBody StudyCreateRequestDto request) {
        Study create = studyService.createStudyRoom(request);
        return ResponseEntity.ok(create);
    }

    // 스터디룸 조회 및 검색
    @GetMapping
    public ResponseEntity<List<StudyResponseDto>> getStudyRooms(
            @RequestParam(value = "keyword", required = false) String keyword
    ) {
        List<StudyResponseDto> responseList;

        if (keyword == null || keyword.isBlank()) {
            // 검색어 없으면 전체 목록
            responseList = studyService.getAllStudyRooms();
        } else {
            // 검색어 있으면 해당 키워드 포함된 제목만
            responseList = studyService.searchStudyByKeyword(keyword);
        }

        return ResponseEntity.ok(responseList);
    }



    // 스터디 종료
    @PatchMapping("/{id}/finish")
    public ResponseEntity<StudyResponseDto> finishStudy(
            @PathVariable Long id,
            @RequestParam Long userId  // 로그인 유저 ID를 프론트에서 넘겨줌
    ) {
        StudyResponseDto responseDto = studyService.finishStudyRoom(id, userId);
        return ResponseEntity.ok(responseDto);
    }


}
