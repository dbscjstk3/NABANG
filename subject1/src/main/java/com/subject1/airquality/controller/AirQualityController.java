package src.main.java.com.subject1.airquality.controller;

import com.subject1.airquality.model.AirQualityData;
import com.subject1.airquality.model.DustForecastData;
import com.subject1.airquality.service.AirQualityService;
import lombok.RequiredArgsConstructor;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

import java.util.List;

@RestController
@RequestMapping("/api")
@RequiredArgsConstructor
public class AirQualityController {
    private final AirQualityService service;

    // 실시간 미세먼지
    @GetMapping("/air-quality")
    public List<AirQualityData> getAirQuality(@RequestParam String stationName) {
        return service.getCurrentAirQuality(stationName);
    }

    // 미세먼지 예보
    @GetMapping("/forecast")
    public List<DustForecastData> getForecast(
            @RequestParam String searchDate,
            @RequestParam String informCode) {
        return service.getDustForecast(searchDate, informCode);
    }
}

