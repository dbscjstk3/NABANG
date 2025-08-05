package com.nabang.ranking.service;

import com.nabang.device.service.DeviceMappingService;
import com.nabang.ranking.client.DeviceRankingDto;
import com.nabang.ranking.client.RankingClient;
import com.nabang.ranking.dto.UserRankingDto;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;

import java.util.List;
import java.util.stream.Collectors;

@Service
@RequiredArgsConstructor
public class RankingServiceImpl implements RankingService {

    private final RankingClient rankingClient;
    private final DeviceMappingService deviceMappingService;

    @Override
    public List<UserRankingDto> getUserStudyTimeRanking(int topN) {
        List<DeviceRankingDto> deviceRanks = rankingClient.getStudyTimeRanking(topN);
        return deviceRanks.stream().map( dr -> {
            Long deviceId = Long.parseLong(dr.getDeviceIdStr());
            Long userId = deviceMappingService.getUserIdForDevice(deviceId);
            return new UserRankingDto(deviceId, userId);
        }).collect(Collectors.toList());
    }
}
