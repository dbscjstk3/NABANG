package src.main.java.com.subject1.airquality.controller;


import com.subject1.airquality.model.AirQualityData;
import com.subject1.airquality.model.DustForecastData;
import com.subject1.airquality.service.AirQualityService;
import lombok.RequiredArgsConstructor;
import org.springframework.ui.Model;
import org.springframework.web.bind.annotation.*;

import java.util.List;

@RestController
@RequestMapping("/api")
@RequiredArgsConstructor
public class ApiController {

    private final AirQualityService airQualityService;

    @GetMapping("/air-quality")
    public List<AirQualityData> getAirQuality(@RequestParam String stationName) {
        return airQualityService.getCurrentAirQuality(stationName);
    }

    @GetMapping("/monitor")
    public String monitorPage(
            @RequestParam(name="stationName", defaultValue="종로구") String station,
            @RequestParam(name="searchDate", required=false) String date,
            @RequestParam(name="informCode", defaultValue="PM10") String code,
            Model model) {

        // 실시간 측정 데이터
        List<AirQualityData> live = airQualityService.getCurrentAirQuality(station);
        model.addAttribute("airQualityData", live);
        model.addAttribute("searchStation", station);

        // 예보 배포 데이터
        if (date != null) {
            List<DustForecastData> forecast = airQualityService.getDustForecast(date, code);
            model.addAttribute("forecastData", forecast);
            model.addAttribute("searchDate", date);
            model.addAttribute("informCode", code);
        }
        return "index";
    }
}