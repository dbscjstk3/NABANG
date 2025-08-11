package com.nabang.ranking.service;

import com.nabang.device.entity.UserDevice;
import com.nabang.device.repository.UserDeviceRepository;
import com.nabang.ranking.client.DeviceRankingDto;
import com.nabang.ranking.client.RankingClient;
import com.nabang.ranking.dto.UserRankingDto;
import com.nabang.user.repository.UserIdNickname;
import com.nabang.user.repository.UserRepository;
import com.nabang.userTier.constant.Tier;
import com.nabang.userTier.entity.UserTier;
import com.nabang.userTier.repository.UserTierRepository;
import feign.FeignException;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.stereotype.Service;

import java.util.*;
import java.util.function.Function;
import java.util.stream.Collectors;

@Slf4j
@Service
@RequiredArgsConstructor
public class RankingServiceImpl implements RankingService {

    private final RankingClient rankingClient;
    private final UserTierRepository userTierRepository;
    private final UserRepository userRepository;
    private final UserDeviceRepository userDeviceRepository;

    @Override
    public List<UserRankingDto> getUserStudyTimeRanking(int topN) {
        // 0) 입력 보정
        final int limit = Math.min(Math.max(topN, 1), 1000);

        // 1) FastAPI 랭킹 호출 (네트워크/디코딩 실패 시 빈 리스트로 안전 복귀)
        List<DeviceRankingDto> ranks;
        try {
            ranks = rankingClient.getStudyTimeRanking(limit);
            log.info("[ranking] fastapi result size={}", ranks.size());
        } catch (FeignException e) {
            log.error("FastAPI ranking 호출 실패(topN={}): {}", limit, e.getMessage());
            return Collections.emptyList();
        } catch (Exception e) {
            log.error("FastAPI ranking 예기치 못한 오류(topN={}): {}", limit, e.getMessage(), e);
            return Collections.emptyList();
        }
        if (ranks == null || ranks.isEmpty()) return Collections.emptyList();

        // 2) deviceId 수집
        List<String> deviceIds = ranks.stream()
                .map(DeviceRankingDto::getDeviceId)
                .filter(Objects::nonNull)
                .distinct()
                .toList();
        if (deviceIds.isEmpty()) return Collections.emptyList();

        // 3) deviceId -> userId 매핑
        List<UserDevice> mappings = userDeviceRepository.findAllByDeviceIdIn(deviceIds);
        Map<String, Long> deviceToUser = mappings.stream()
                .collect(Collectors.toMap(UserDevice::getDeviceId, UserDevice::getUserId, (a, b) -> a));

        // 4) userId 수집
        Set<Long> userIds = deviceToUser.values().stream()
                .filter(Objects::nonNull)
                .collect(Collectors.toSet());
        if (userIds.isEmpty()) return Collections.emptyList();

        // 5) userId -> nickname
        Map<Long, String> nicknameMap = userRepository.findNicknamesByUserIdIn(userIds).stream()
                .collect(Collectors.toMap(UserIdNickname::getUserId, UserIdNickname::getNickname));

        // 6) userId -> tier
        Map<Long, UserTier> tierMap = userTierRepository.findByUserIdIn(userIds).stream()
                .collect(Collectors.toMap(UserTier::getUserId, Function.identity()));

        // 7) 최종 조립 (FastAPI 순서 유지)
        return ranks.stream()
                .map(dr -> {
                    String deviceId = dr.getDeviceId();
                    Long userId = deviceToUser.get(deviceId);
                    if (userId == null) return null; // 매핑 없는 디바이스는 스킵

                    String nickname = nicknameMap.getOrDefault(userId, "(미등록)");
                    Tier tier = Optional.ofNullable(tierMap.get(userId))
                            .map(UserTier::getTier)
                            .orElse(Tier.EGG);

                    int minutes = (int) Math.max(0, dr.getPureStudyTime()); // 음수 방지

                    return UserRankingDto.builder()
                            .nickname(nickname)
                            .pureStudyTime(minutes) // 분 단위
                            .tier(tier)
                            .build();
                })
                .filter(Objects::nonNull)
                .collect(Collectors.toList());
    }
}
