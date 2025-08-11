package com.nabang.summary.client;

import com.fasterxml.jackson.annotation.JsonFormat;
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

    @JsonFormat(shape = JsonFormat.Shape.STRING,
            pattern = "yyyy-MM-dd['T'HH:mm[:ss][.SSS]]")
    private LocalDate date;

    @JsonProperty("avg_concentration")
    private double avgConcentration;

    @JsonProperty("sum_pure_study_time")
    private int sumPureStudyTime;

}
