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
import org.springframework.beans.factory.annotation.Value;
import org.springframework.http.ResponseEntity;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.web.client.RestTemplate;

import java.time.LocalDateTime;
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

    @Value("${fastapi.base-url:http://i13a101.p.ssafy.io/api/fastapi}")
    private String fastapiBaseUrl;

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


    @Transactional
    public void finishStudyRoom(Long roomId, Long requestUserId) {
        log.info("스터디룸 종료 시작 - roomId: {}, requestUserId: {}", roomId, requestUserId);
        
        Study study = studyRepository.findById(roomId)
                .orElseThrow(() -> new IllegalArgumentException("해당 스터디룸이 없습니다."));

        if (!study.getCreatorId().equals(requestUserId)) {
            throw new SecurityException("스터디 종료 권한이 없습니다.");
        }

        log.info("스터디룸 권한 확인 완료 - creatorId: {}", study.getCreatorId());

        // 스터디룸과 관련된 참여자 정보 먼저 삭제
        List<StudyParticipant> participants = studyParticipantRepository.findByRoomId(roomId);
        log.info("참여자 정보 삭제 시작 - 참여자 수: {}", participants.size());
        studyParticipantRepository.deleteAll(participants);
        log.info("참여자 정보 삭제 완료");
        
        // 스터디룸 삭제
        log.info("스터디룸 삭제 시작 - roomId: {}", roomId);
        studyRepository.deleteById(roomId);
        log.info("스터디룸 삭제 완료 - roomId: {}", roomId);
        
        // 삭제 확인
        boolean isDeleted = !studyRepository.existsById(roomId);
        log.info("스터디룸 삭제 확인 - roomId: {}, 삭제됨: {}", roomId, isDeleted);
        
        if (!isDeleted) {
            throw new RuntimeException("스터디룸 삭제에 실패했습니다.");
        }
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
                .orElse("(탈퇴한 사용자");

        return StudyResponseDto.fromEntity(study, hostNickname);
    }

    public FocusResponseDto getFocusScores(Long roomId, Long myUserId, FocusRequestDto request) {
        log.info("집중도 요청 시작 - roomId: {}, myUserId: {}, participantIds: {}", roomId, myUserId, request.getParticipantIds());
        
        try {
            // 1. userId → deviceId 변환
            List<String> deviceIds = request.getParticipantIds().stream()
                    .map(userId -> {
                        try {
                            String deviceId = deviceMappingServiceImpl.getDeviceIdForUser(userId);
                            log.debug("사용자 {} -> 디바이스 ID: {}", userId, deviceId);
                            return deviceId;
                        } catch (Exception e) {
                            log.warn("사용자 {}의 디바이스 ID 매핑 실패: {}", userId, e.getMessage());
                            return null;
                        }
                    })
                    .filter(deviceId -> deviceId != null) // null 값 제거
                    .collect(Collectors.toList());

            log.info("변환된 디바이스 ID 목록: {}", deviceIds);

            if (deviceIds.isEmpty()) {
                log.warn("디바이스 ID가 없음 - 기본값 반환");
                // deviceId가 없으면 기본값 반환
                return FocusResponseDto.builder()
                        .myFocusScore(0)
                        .participantFocusScores(new HashMap<>())
                        .build();
            }

            // 2. FastAPI 서버에 요청
            String fastApiUrl = fastapiBaseUrl + "/focus";
            log.info("FastAPI 서버 요청 URL: {}", fastApiUrl);
            
            FastApiFocusRequestDto fastApiRequest = new FastApiFocusRequestDto(deviceIds);
            log.info("FastAPI 요청 데이터: {}", fastApiRequest);
            
            ResponseEntity<FastApiFocusResponseDto[]> fastApiResponse = restTemplate.postForEntity(
                    fastApiUrl,
                    fastApiRequest,
                    FastApiFocusResponseDto[].class
            );

            log.info("FastAPI 응답 상태: {}", fastApiResponse.getStatusCode());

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
