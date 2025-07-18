// src/main/java/com/subject1/airquality/service/AirQualityService.java
package com.subject1.airquality.service;

import com.subject1.airquality.model.*;
import com.fasterxml.jackson.databind.ObjectMapper;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.http.*;
import org.springframework.scheduling.annotation.Scheduled;
import org.springframework.stereotype.Service;
import org.springframework.web.client.RestTemplate;
import org.springframework.web.util.UriComponentsBuilder;

import java.net.URI;
import java.util.Collections;
import java.util.List;

@Service
@Slf4j
@RequiredArgsConstructor
public class AirQualityService {

    @Value("${api.airquality.key}")
    private String apiKey;

    @Value("${api.airquality.measurement-url}")
    private String measurementUrl;

    @Value("${api.airquality.forecast-url}")
    private String forecastUrl;

    private final RestTemplate restTemplate;
    private final ObjectMapper objectMapper;

    /** 1. 실시간 측정치 조회 */
    public List<AirQualityData> getCurrentAirQuality(String stationName) {
        URI uri = UriComponentsBuilder
                .fromHttpUrl(measurementUrl)
                .queryParam("serviceKey", apiKey)
                .queryParam("stationName", stationName)
                .queryParam("dataTerm", "DAILY")
                .queryParam("ver", "1.3")
                .queryParam("returnType", "json")
                .queryParam("numOfRows", 10)
                .queryParam("pageNo", 1)
                .build().encode().toUri();

        log.info("【측정치조회】 GET {}", uri);
        String body = restTemplate.getForObject(uri, String.class);
        if (body == null || !body.trim().startsWith("{")) {
            log.error("측정치 조회 오류 (XML/빈): {}", body);
            return Collections.emptyList();
        }

        try {
            ApiResponse resp = objectMapper.readValue(body, ApiResponse.class);
            ApiResponse.Body respBody = resp.getResponse().getBody();
            ApiResponse.Header hdr = respBody.getHeader();
            if (!"00".equals(hdr.getResultCode())) {
                log.error("측정 API 에러 코드={} msg={}", hdr.getResultCode(), hdr.getResultMsg());
                return Collections.emptyList();
            }
            return respBody.getItems();
        } catch (Exception ex) {
            log.error("측정 응답 파싱 실패", ex);
            return Collections.emptyList();
        }
    }

    /** 2. 예보 배포 조회 */
    public List<DustForecastData> getDustForecast(String searchDate, String informCode) {
        URI uri = UriComponentsBuilder
                .fromHttpUrl(forecastUrl)
                .queryParam("serviceKey", apiKey)
                .queryParam("returnType", "json")
                .queryParam("numOfRows", 10)
                .queryParam("pageNo", 1)
                .queryParam("searchDate", searchDate)
                .queryParam("InformCode", informCode)
                .build().encode().toUri();

        log.info("【예보조회】 GET {}", uri);
        String body = restTemplate.getForObject(uri, String.class);
        if (body == null || !body.trim().startsWith("{")) {
            log.error("예보 조회 오류 (XML/빈): {}", body);
            return Collections.emptyList();
        }

        try {
            DustForecastResponse resp = objectMapper.readValue(body, DustForecastResponse.class);
            var hdr = resp.getResponse().getHeader();
            if (!"00".equals(hdr.getResultCode())) {
                log.error("예보 API 에러 코드={} msg={}", hdr.getResultCode(), hdr.getResultMsg());
                return Collections.emptyList();
            }
            return resp.getResponse().getBody().getItems();
        } catch (Exception ex) {
            log.error("예보 응답 파싱 실패", ex);
            return Collections.emptyList();
        }
    }

    // (옵션) 예시 스케줄: 매일 새벽 1시 예보 업데이트
    @Scheduled(cron = "0 0 1 * * *")
    public void updateForecast() {
        List<DustForecastData> list = getDustForecast("2025-07-18", "PM10");
        log.info("Fetched {} forecast entries", list.size());
    }
}
