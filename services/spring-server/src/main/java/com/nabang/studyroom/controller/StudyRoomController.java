package com.nabang.studyroom.controller;

import com.nabang.studyroom.model.dto.StudyCreateRequestDto;
import com.nabang.studyroom.model.dto.StudyResponseDto;
import com.nabang.studyroom.model.entity.Study;
import com.nabang.studyroom.model.service.StudyServiceImpl;
import com.nabang.user.repository.UserRepository;
import jakarta.servlet.http.HttpServletRequest;
import lombok.RequiredArgsConstructor;
import org.springframework.http.ResponseEntity;
import org.springframework.security.core.Authentication;
import org.springframework.security.core.context.SecurityContextHolder;
import org.springframework.web.bind.annotation.*;

import java.util.List;

@RestController
@RequiredArgsConstructor
@RequestMapping("/spring/studyroom")
public class StudyRoomController {

    private final StudyServiceImpl studyServiceImpl;
    private final UserRepository userRepository;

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

    // 스터디룸 참여
    @PostMapping("/{roomId}/join")
    public ResponseEntity<String> joinStudyRoom(@PathVariable Long roomId) {
        Authentication authentication = SecurityContextHolder.getContext().getAuthentication();
        String email = authentication.getName();

        // 로그 찍기
//        System.out.println("🔥 로그인한 사용자 이메일: " + email);

        Long userId = userRepository.findByEmail(email)
                .orElseThrow(() -> new RuntimeException("❗ 유저를 찾을 수 없습니다: " + email))
                .getUserId();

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
    public ResponseEntity<String> leaveStudyRoom(
            @PathVariable Long roomId
    ) {
        Authentication authentication = SecurityContextHolder.getContext().getAuthentication();
        String email = authentication.getName();

        Long userId = userRepository.findByEmail(email)
                .orElseThrow(() -> new RuntimeException("유저를 찾을 수 없습니다."))
                .getUserId();

        studyServiceImpl.leaveStudyRoom(roomId, userId);
        return ResponseEntity.ok("스터디룸에서 성공적으로 나갔습니다.");
    }



}
