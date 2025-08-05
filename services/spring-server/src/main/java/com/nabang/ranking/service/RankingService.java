package com.nabang.ranking.service;

import com.nabang.ranking.dto.UserRankingDto;

import java.util.List;

public interface RankingService {
    List<UserRankingDto> getUserStudyTimeRanking(int topN);
}
