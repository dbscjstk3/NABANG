package com.nabang.ranking.service;

import com.nabang.ranking.dto.UserRankingDto;

import java.util.List;

public interface RankService {
    List<UserRankingDto> getUserStudyTimeRanking(int topN);
}
