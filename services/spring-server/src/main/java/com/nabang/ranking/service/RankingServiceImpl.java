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
        final int limit = Math.min(Math.max(topN, 1), 1000);

        List<DeviceRankingDto> ranks;
        try {
            ranks = rankingClient.getStudyTimeRanking(limit);
        } catch (Exception e) {
            log.error("FastAPI ranking 실패(topN={}): {}", limit, e.getMessage(), e);
            return Collections.emptyList();
        }
        if (ranks == null || ranks.isEmpty()) return Collections.emptyList();

        // 1) deviceIds 수집(+trim)
        List<String> deviceIds = ranks.stream()
                .map(DeviceRankingDto::getDeviceId)
                .filter(Objects::nonNull)
                .map(String::trim)
                .distinct()
                .toList();

        // 2) deviceId -> userId
        Map<String, Long> deviceToUser = userDeviceRepository.findAllByDeviceIdIn(deviceIds).stream()
                .collect(Collectors.toMap(
                        ud -> ud.getDeviceId() == null ? "" : ud.getDeviceId().trim(),
                        UserDevice::getUserId,
                        (a, b) -> a));

        // 3) userId -> nickname / tier
        Set<Long> userIds = deviceToUser.values().stream().filter(Objects::nonNull).collect(Collectors.toSet());
        Map<Long, String> nicknameMap = userRepository.findNicknamesByUserIdIn(userIds).stream()
                .collect(Collectors.toMap(UserIdNickname::getUserId, UserIdNickname::getNickname));
        Map<Long, Tier> tierMap = userTierRepository.findByUserIdIn(userIds).stream()
                .collect(Collectors.toMap(UserTier::getUserId, UserTier::getTier));

        log.info("[ranking] fastapi={}, mappedDevices={}, mappedUsers={}",
                ranks.size(), deviceToUser.size(), userIds.size());

        // 4) 최종 조립(매핑 없으면 기본값으로 노출)
        return ranks.stream().map(dr -> {
            String deviceId = Optional.ofNullable(dr.getDeviceId()).map(String::trim).orElse("(unknown)");
            Long userId = deviceToUser.get(deviceId);

            String nickname;
            Tier tier;
            if (userId == null) {
                // ✅ 매핑이 없어도 보여주기(임시)
                nickname = deviceId;     // 또는 "익명"
                tier = Tier.EGG;
            } else {
                nickname = Optional.ofNullable(nicknameMap.get(userId)).orElse(deviceId);
                tier = Optional.ofNullable(tierMap.get(userId)).orElse(Tier.EGG);
            }

            int minutes = (int) Math.max(0, dr.getPureStudyTime());
            return UserRankingDto.builder()
                    .nickname(nickname)
                    .pureStudyTime(minutes)
                    .tier(tier)
                    .build();
        }).collect(Collectors.toList());
    }

}
