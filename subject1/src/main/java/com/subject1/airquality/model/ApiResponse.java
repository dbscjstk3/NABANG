// src/main/java/com/subject1/airquality/model/ApiResponse.java
package src.main.java.com.subject1.airquality.model;

import com.fasterxml.jackson.annotation.JsonIgnoreProperties;
import lombok.Data;

import java.util.List;

@Data
@JsonIgnoreProperties(ignoreUnknown = true)
public class ApiResponse {
    private ResponseWrapper response;

    @Data
    @JsonIgnoreProperties(ignoreUnknown = true)
    public static class ResponseWrapper {
        private Body body;
    }

    @Data
    @JsonIgnoreProperties(ignoreUnknown = true)
    public static class Body {
        private int totalCount;
        private int pageNo;
        private int numOfRows;
        private List<AirQualityData> items;
        private Header header;   // ← header가 이제 body 안에 있습니다!
    }

    @Data
    @JsonIgnoreProperties(ignoreUnknown = true)
    public static class Header {
        private String resultCode;
        private String resultMsg;
    }
}
