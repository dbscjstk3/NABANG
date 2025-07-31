package com.nabang.userDailyLog.service;

import org.springframework.data.mongodb.core.MongoTemplate;
import org.springframework.data.mongodb.core.aggregation.Aggregation;
import org.springframework.data.mongodb.core.aggregation.GroupOperation;
import org.springframework.data.mongodb.core.aggregation.MatchOperation;
import org.springframework.data.mongodb.core.aggregation.ProjectionOperation;
import org.springframework.data.mongodb.core.query.Criteria;
import org.springframework.stereotype.Service;
import com.nabang.userDailyLog.dto.AggregatedDailyLog;

import java.time.Instant;
import java.time.LocalDate;
import java.time.ZoneId;
import java.util.List;

@Service
public class DailyLogAggregationService {

    private final MongoTemplate mongoTemplate;

    public DailyLogAggregationService(MongoTemplate mongoTemplate) {
        this.mongoTemplate = mongoTemplate;
    }

    public List<AggregatedDailyLog> aggregatedYesterday() {
        // 날짜 범위(1일 전) 계산
        LocalDate yesterday = LocalDate.now().minusDays(1);
        Instant start = yesterday.atStartOfDay(ZoneId.systemDefault()).toInstant();
        Instant end = yesterday.plusDays(1).atStartOfDay(ZoneId.systemDefault()).toInstant();

        // MongoDB Aggregation 파이프라인 빌드
        MatchOperation matchDate = Aggregation.match(Criteria.where("timestamp").gte(start).lt(end));
        // grouping
        GroupOperation groupByUser = Aggregation.group("userId")
                .avg("concentration").as("avgConcentration")
                .sum("studyTime").as("pureStudyTime");
        // 날짜(1일전) 추가
        ProjectionOperation project = Aggregation.project()
                .and("_id").as("userId")
                .and("avgConcentration").as("avgConcentration")
                .and("pureStudyTime").as("pureStudyTime")
                .andExpression("'" + yesterday.toString() + "'").as("logDate");

        Aggregation aggregation = Aggregation.newAggregation(matchDate, groupByUser, project);

        // 집계
        List<AggregatedDailyLog> results = mongoTemplate.aggregate(aggregation, "sensor_logs",
                AggregatedDailyLog.class).getMappedResults();
        return results;
    }
}
