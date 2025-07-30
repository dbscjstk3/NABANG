package userDailyLog.dto;

import lombok.Getter;
import lombok.Setter;

import java.time.LocalDate;

@Getter
@Setter
public class AggregatedDailyLog {
    private Long userId;
    private double avgConcentration;
    private int totalStudyTime;
    private LocalDate logDate;
}
