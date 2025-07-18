// src/main/java/com/subject1/airquality/model/DustForecastData.java
package src.main.java.com.subject1.airquality.model;

import com.fasterxml.jackson.annotation.JsonIgnoreProperties;
import lombok.Data;

@Data
@JsonIgnoreProperties(ignoreUnknown = true)
public class DustForecastData {
    private String informData;
    private String dataTime;
    private String informGrade;
    private String informOverall;
    private String informCause;
    private String informCode;
    private String actionKnack;
    private String imageUrl1;
    private String imageUrl2;
    private String imageUrl3;
    private String imageUrl4;
    private String imageUrl5;
    private String imageUrl6;
}
