// src/main/java/com/subject1/airquality/model/DustForecastResponse.java
package src.main.java.com.subject1.airquality.model;

import com.fasterxml.jackson.annotation.JsonIgnoreProperties;
import lombok.Data;

import java.util.List;

@Data
@JsonIgnoreProperties(ignoreUnknown = true)
public class DustForecastResponse {

    private ForecastWrapper response;

    @Data
    @JsonIgnoreProperties(ignoreUnknown = true)
    public static class ForecastWrapper {
        private ForecastBody body;
        private Header header;
    }

    @Data
    @JsonIgnoreProperties(ignoreUnknown = true)
    public static class ForecastBody {
        private int totalCount;
        private int pageNo;
        private int numOfRows;
        private List<DustForecastData> items;
    }

    @Data
    @JsonIgnoreProperties(ignoreUnknown = true)
    public static class Header {
        private String resultCode;
        private String resultMsg;
    }
}
