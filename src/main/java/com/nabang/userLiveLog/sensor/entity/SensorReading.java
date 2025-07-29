package com.nabang.userLiveLog.sensor.entity;

import lombok.*;
import org.springframework.data.annotation.Id;
import org.springframework.data.mongodb.core.mapping.Document;

import java.time.Instant;

@Document(collation = "sensor_readings")
@Getter
@Setter
@NoArgsConstructor
@AllArgsConstructor
@Builder
public class SensorReading {

    @Id
    private String id;

    private int deviceId;

    private double concentration;

    private Sensor sensor;

    private Instant timestamp;

    @Getter
    @Setter
    @NoArgsConstructor
    @AllArgsConstructor
    public static class Sensor {
        private double tmp;
        private double humidity;
        private double illuminance;
    }
}
