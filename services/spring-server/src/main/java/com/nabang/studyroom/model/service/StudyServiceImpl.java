package com.nabang.studyroom.model.service;

import com.nabang.device.service.DeviceMappingServiceImpl;
import com.nabang.studyroom.model.dto.*;
import com.nabang.studyroom.model.entity.Study;
import com.nabang.studyroom.model.entity.StudyParticipant;
import com.nabang.studyroom.model.entity.StudyParticipantId;
import com.nabang.studyroom.model.repository.StudyParticipantRepository;
import com.nabang.studyroom.model.repository.StudyRepository;
import com.nabang.user.entity.User;
import com.nabang.user.repository.UserRepository;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.http.ResponseEntity;
import org.springframework.stereotype.Service;
import org.springframework.web.client.RestTemplate;

import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.stream.Collectors;

@Slf4j
@Service
@RequiredArgsConstructor
public class StudyServiceImpl implements  StudyService {

    private final StudyRepository studyRepository;
    private final StudyParticipantRepository studyParticipantRepository;
    private final UserRepository userRepository;
    private final DeviceMappingServiceImpl deviceMappingServiceImpl;
    private final RestTemplate restTemplate;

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
            return;  // ✅ 참여자는 이미 있고 → 인원 수도 그대로 유지
        }

        // 참여자 저장
        StudyParticipant participant = StudyParticipant.builder()
                .roomId(roomId)
                .userId(userId)
                .build();
        studyParticipantRepository.save(participant);

        // 인원 수 +1
        study.setCurrentParticipant(study.getCurrentParticipant() + 1);
        studyRepository.save(study);
    }



    @Override
    public void leaveStudyRoom(Long roomId, Long userId) {
        StudyParticipantId id = new StudyParticipantId(roomId, userId);

        if (!studyParticipantRepository.existsById(id)) {
            throw new RuntimeException("참여 정보가 존재하지 않습니다.");
        }

        studyParticipantRepository.deleteById(id);

        // 스터디 인원 수 감소
        Study study = studyRepository.findById(roomId)
                .orElseThrow(() -> new RuntimeException("스터디가 존재하지 않습니다."));
        study.setCurrentParticipant(study.getCurrentParticipant() - 1);
        studyRepository.save(study);
    }

    // 스터디비디오룸 입장(조회)
    @Override
    public StudyResponseDto getStudyRoomById(Long roomId) {
        Study study = studyRepository.findById(roomId)
                .orElseThrow(() -> new RuntimeException("해당 스터디가 존재하지 않습니다."));

        String hostNickname = userRepository.findById(study.getCreatorId())
                .map(User::getNickname)
                .orElseGet(() -> {
                    log.warn("호스트 유저를 찾을 수 없음. roomId={}, creatorId={}", roomId, study.getCreatorId());
                    return "(탈퇴/미등록 사용자)";
                });

        return StudyResponseDto.fromEntity(study, hostNickname);
    }

    public FocusResponseDto getFocusScores(Long roomId, Long myUserId, FocusRequestDto request) {
        if (!roomId.equals(request.getRoomId())) {
            throw new IllegalArgumentException("요청의 roomId가 URL과 일치하지 않습니다.");
        }

        try {
            // 1. userId → deviceId 변환
            List<String> deviceIds = request.getParticipantIds().stream()
                    .map(userId -> {
                        try {
                            return deviceMappingServiceImpl.getDeviceIdForUser(userId);
                        } catch (Exception e) {
                            // 매핑되지 않은 사용자는 건너뛰기
                            return null;
                        }
                    })
                    .filter(deviceId -> deviceId != null) // null 값 제거
                    .collect(Collectors.toList());

            if (deviceIds.isEmpty()) {
                // deviceId가 없으면 기본값 반환
                return FocusResponseDto.builder()
                        .myFocusScore(0)
                        .participantFocusScores(new HashMap<>())
                        .build();
            }

            // 2. FastAPI 서버에 요청
            FastApiFocusRequestDto fastApiRequest = new FastApiFocusRequestDto(deviceIds);
            ResponseEntity<FastApiFocusResponseDto[]> fastApiResponse = restTemplate.postForEntity(
                    "http://localhost:8000/api/fastapi/focus",
                    fastApiRequest,
                    FastApiFocusResponseDto[].class
            );

            // 3. 응답 처리
            String myDeviceId = null;
            try {
                myDeviceId = deviceMappingServiceImpl.getDeviceIdForUser(myUserId);
            } catch (Exception e) {
                // 현재 사용자의 deviceId를 찾을 수 없는 경우
            }

            Integer myFocusScore = null;
            Map<String, Integer> participantFocusScores = new HashMap<>();

            if (fastApiResponse.getBody() != null) {
                for (FastApiFocusResponseDto res : fastApiResponse.getBody()) {
                    participantFocusScores.put(res.getDeviceId(), res.getFocusScore());
                    if (myDeviceId != null && res.getDeviceId().equals(myDeviceId)) {
                        myFocusScore = res.getFocusScore();
                    }
                }
            }

            return FocusResponseDto.builder()
                    .myFocusScore(myFocusScore != null ? myFocusScore : 0)
                    .participantFocusScores(participantFocusScores)
                    .build();

        } catch (Exception e) {
            // API 호출 실패 시 기본값 반환
            return FocusResponseDto.builder()
                    .myFocusScore(0)
                    .participantFocusScores(new HashMap<>())
                    .build();
        }
    }

    // 스터디룸 참여자 목록 조회
    @Override
    public List<ParticipantDto> getStudyRoomParticipants(Long roomId) {
        List<StudyParticipant> participants = studyParticipantRepository.findByRoomId(roomId);
        
        return participants.stream()
                .map(participant -> {
                    try {
                        String nickname = userRepository.findById(participant.getUserId())
                                .map(user -> user.getNickname())
                                .orElse("알 수 없음");
                        
                        return ParticipantDto.builder()
                                .userId(participant.getUserId())
                                .nickname(nickname)
                                .focusScore(0) // 기본값, 실제 집중도는 별도 API로 조회
                                .build();
                    } catch (Exception e) {
                        return ParticipantDto.builder()
                                .userId(participant.getUserId())
                                .nickname("알 수 없음")
                                .focusScore(0)
                                .build();
                    }
                })
                .collect(Collectors.toList());
    }


}
