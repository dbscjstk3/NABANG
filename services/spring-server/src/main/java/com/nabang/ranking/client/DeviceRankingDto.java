package com.nabang.ranking.client;

import com.fasterxml.jackson.annotation.JsonProperty;
import lombok.Getter;

@Getter
public class DeviceRankingDto {

    @JsonProperty("user_id")
    private String deviceIdStr;

    @JsonProperty("study_time")
    private double studyTime;

}
