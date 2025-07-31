package com.nabang.ranking.service;

import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.data.redis.core.RedisTemplate;
import org.springframework.data.redis.core.ZSetOperations;
import org.springframework.stereotype.Service;

import java.util.Set;

@Slf4j
@RequiredArgsConstructor
@Service
public class RealTimeRankingService {

    private final RedisTemplate<String, Object> redisTemplate;
    private static final String RANKING_KEY = "focus:realtime:ranking";

    // 실시간 랭킹 갱신
    public void incrementScore(Long userId, double scoreDelta) {
        redisTemplate.opsForZSet().incrementScore(RANKING_KEY, userId, scoreDelta);
        log.info("[실시간 랭킹] 업데이트 userId: {}, delta: {}", userId, scoreDelta);
    }

    // top N
    public Set<Object> getTopRanking(int N) {
        return redisTemplate.opsForZSet().reverseRange(RANKING_KEY, 0, N - 1);
    }

    // top N의 사용자와 점수 반환
    public Set<ZSetOperations.TypedTuple<Object>> getTopRankingWithScores(Long userId, int N) {
        return redisTemplate.opsForZSet().reverseRangeWithScores(RANKING_KEY, 0, N - 1);
    }

    // 한 유저의 등수 조회
    public Long getUserRank(Long userId) {
        Long rank = redisTemplate.opsForZSet().rank(RANKING_KEY, userId);
        return rank != null? (rank + 1) : null;
    }

    public Double getUserScore(Long userId) {
        return redisTemplate.opsForZSet().score(RANKING_KEY, userId);
    }

}
