package com.nabang.summary.client;

import com.fasterxml.jackson.annotation.JsonIgnoreProperties;
import com.fasterxml.jackson.annotation.JsonProperty;
import lombok.Getter;
import lombok.Setter;

import java.time.LocalDate;

@Getter
@Setter
@JsonIgnoreProperties(ignoreUnknown = true)
public class DailySummaryDto {

    @JsonProperty("device_id")
    private String deviceId;

    private LocalDate date;

    @JsonProperty("avg_Concentration")
    private double avgConcentration;

    @JsonProperty("sum_pure_study_time")
    private int sumPureStudyTime;

}
