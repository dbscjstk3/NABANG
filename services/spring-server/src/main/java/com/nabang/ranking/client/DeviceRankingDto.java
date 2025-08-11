package com.nabang.ranking.client;

import com.fasterxml.jackson.annotation.JsonProperty;
import lombok.Getter;
import lombok.Setter;

@Getter
@Setter
public class DeviceRankingDto {

    @JsonProperty("device_id")
    private String deviceId;

    @JsonProperty("pure_study_time")
    private double pureStudyTime;

    @JsonProperty("nickname")
    private String nickname;

    @JsonProperty("tier")
    private String tier;

}
