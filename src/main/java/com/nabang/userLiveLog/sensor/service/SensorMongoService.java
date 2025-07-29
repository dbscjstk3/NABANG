package com.nabang.userLiveLog.sensor.service;

import com.fasterxml.jackson.databind.JsonNode;
import com.nabang.userLiveLog.sensor.entity.SensorReading;
import com.nabang.userLiveLog.sensor.repository.SensorReadingRepository;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.stereotype.Service;

import java.time.Instant;

@Service
@RequiredArgsConstructor
@Slf4j
public class SensorMongoService {

    private final SensorReadingRepository sensorReadingRepository;

    public void saveSensorReadingToMongo(JsonNode data) {
        int deviceId = data.path("deviceId").asInt();
        double concentration = data.path("concentration").asDouble();
        JsonNode sensor = data.path("sensor");

        SensorReading reading = SensorReading.builder()
                .deviceId(deviceId)
                .concentration(concentration)
                .sensor(new SensorReading.Sensor(
                        sensor.path("tmp").asDouble(),
                        sensor.path("humidity").asDouble(),
                        sensor.path("illuminance").asDouble()))
                .timestamp(Instant.ofEpochMilli(data.path("timestamp").asLong()))
                .build();

        sensorReadingRepository.save(reading);
        log.info("[MongoDB 저장 완료] deviceId: {}, timestamp:{}", deviceId, reading.getTimestamp());
    }
}
