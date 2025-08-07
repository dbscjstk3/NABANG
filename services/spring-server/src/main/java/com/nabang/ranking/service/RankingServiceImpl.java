package com.nabang.ranking.service;

import com.nabang.device.service.DeviceMappingService;
import com.nabang.ranking.client.DeviceRankingDto;
import com.nabang.ranking.client.RankingClient;
import com.nabang.ranking.dto.UserRankingDto;
import com.nabang.userTier.entity.UserTier;
import com.nabang.userTier.repository.UserTierRepository;
import jakarta.persistence.EntityNotFoundException;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;

import java.util.List;
import java.util.stream.Collectors;

@Service
@RequiredArgsConstructor
public class RankingServiceImpl implements RankingService {

    private final RankingClient rankingClient;
    private final DeviceMappingService deviceMappingService;
    private final UserTierRepository userTierRepository;

    @Override
    public List<UserRankingDto> getUserStudyTimeRanking(int topN) {
        List<DeviceRankingDto> deviceRanks = rankingClient.getStudyTimeRanking(topN);
        return deviceRanks.stream().map( dr -> {
            String deviceId = dr.getDeviceIdStr();
            Long userId = deviceMappingService.getUserIdForDevice(deviceId);
            UserTier userTier = userTierRepository.findByUserId(userId)
                            .orElseThrow(() -> new EntityNotFoundException("UserTier을 찾지 못했습니다."));

            return UserRankingDto.builder()
                    .nickname(userTier.getNickname())
                    .pureStudyTime(userTier.getPureStudyTime())
                    .tier(userTier.getTier())
                    .build();
        }).collect(Collectors.toList());
    }
}
