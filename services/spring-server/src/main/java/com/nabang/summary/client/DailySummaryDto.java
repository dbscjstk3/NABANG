package com.nabang.summary.client;

import lombok.Getter;
import lombok.Setter;

import java.time.LocalDate;

@Getter
@Setter
public class DailySummaryDto {

    private Long deviceId;
    private LocalDate date;
    private double avgConcentration;
    private int sumPureStudyTime;

}
