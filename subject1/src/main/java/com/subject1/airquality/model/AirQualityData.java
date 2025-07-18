package src.main.java.com.subject1.airquality.model;

import lombok.Data;
import lombok.NoArgsConstructor;
import lombok.AllArgsConstructor;

@Data
@NoArgsConstructor
@AllArgsConstructor
public class AirQualityData {
    private String stationName;
    private String dataTime;
    private String so2Grade;
    private String coGrade;
    private String o3Grade;
    private String no2Grade;
    private String pm10Grade;
    private String pm25Grade;
    private String khaiGrade;
    private String khaiValue;
    private String so2Value;
    private String coValue;
    private String o3Value;
    private String no2Value;
    private String pm10Value;
    private String pm25Value;
}
