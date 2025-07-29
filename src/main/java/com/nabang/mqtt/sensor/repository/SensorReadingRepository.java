package com.nabang.mqtt.sensor.repository;

import com.nabang.mqtt.sensor.entity.SensorReading;
import org.springframework.data.mongodb.repository.MongoRepository;

public interface SensorReadingRepository extends MongoRepository<SensorReading, String> {
}
