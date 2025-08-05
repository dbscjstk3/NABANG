package com.nabang.studyroom.controller;


import com.nabang.studyroom.model.dto.StudyCreateRequestDto;
import com.nabang.studyroom.model.dto.StudyResponseDto;
import com.nabang.studyroom.model.service.StudyServiceImpl;
import lombok.RequiredArgsConstructor;
import org.springframework.http.ResponseEntity;
import org.springframework.security.core.Authentication;
import org.springframework.web.bind.annotation.*;

import java.security.Principal;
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
}
