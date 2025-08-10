package com.nabang.ranking.service;

import com.nabang.device.entity.UserDevice;
import com.nabang.device.repository.UserDeviceRepository;
import com.nabang.device.service.DeviceMappingService;
import com.nabang.ranking.client.DeviceRankingDto;
import com.nabang.ranking.client.RankingClient;
import com.nabang.ranking.dto.UserRankingDto;
import com.nabang.user.repository.UserIdNickname;
import com.nabang.user.repository.UserRepository;
import com.nabang.userTier.constant.Tier;
import com.nabang.userTier.entity.UserTier;
import com.nabang.userTier.repository.UserTierRepository;
import jakarta.persistence.EntityNotFoundException;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;

import java.util.*;
import java.util.function.Function;
import java.util.stream.Collectors;

@Service
@RequiredArgsConstructor
public class RankingServiceImpl implements RankingService {

    private final RankingClient rankingClient;
    private final UserTierRepository userTierRepository;
    private final UserRepository userRepository;
    private final UserDeviceRepository userDeviceRepository;

    @Override
    public List<UserRankingDto> getUserStudyTimeRanking(int topN) {
        // 1) FastAPI 랭킹 (device_id, pure_study_time)
        List<DeviceRankingDto> ranks = rankingClient.getStudyTimeRanking(topN);
        if (ranks == null || ranks.isEmpty()) return List.of();

        // 2) deviceId 수집
        List<String> deviceIds = ranks.stream()
                .map(DeviceRankingDto::getDeviceId)
                .filter(Objects::nonNull)
                .toList();
        if (deviceIds.isEmpty()) return List.of();

        // 3) deviceId -> userId 배치 매핑
        List<UserDevice> mappings = userDeviceRepository.findAllByDeviceIdIn(deviceIds);
        Map<String, Long> deviceToUser = mappings.stream()
                .collect(Collectors.toMap(UserDevice::getDeviceId, UserDevice::getUserId));

        // 4) userId 수집
        Set<Long> userIds = deviceToUser.values().stream()
                .filter(Objects::nonNull)
                .collect(Collectors.toSet());
        if (userIds.isEmpty()) return List.of();

        // 5) userId -> nickname 배치 조회
        Map<Long, String> nicknameMap = userRepository.findNicknamesByUserIdIn(userIds).stream()
                .collect(Collectors.toMap(UserIdNickname::getUserId, UserIdNickname::getNickname));

        // 6) userId -> tier 배치 조회
        Map<Long, UserTier> tierMap = userTierRepository.findByUserIdIn(userIds).stream()
                .collect(Collectors.toMap(UserTier::getUserId, Function.identity()));

        // 7) 최종 조립 (FastAPI 순서 유지)
        return ranks.stream()
                .map(dr -> {
                    String deviceId = dr.getDeviceId();
                    Long userId = deviceToUser.get(deviceId);
                    if (userId == null) {
                        // 매핑 없음: 스킵하거나 placeholder 처리
                        return null;
                    }
                    String nickname = nicknameMap.getOrDefault(userId, "(미등록)");

                    Tier tier = Optional.ofNullable(tierMap.get(userId))
                            .map(UserTier::getTier)
                            .orElse(Tier.EGG);

                    return UserRankingDto.builder()
                            .nickname(nickname)
                            // FastAPI의 오늘 분(pure_study_time) 사용
                            .pureStudyTime(dr.getPureStudyTime())
                            .tier(tier)
                            .build();
                })
                .filter(Objects::nonNull)
                .collect(Collectors.toList());
    }
}
