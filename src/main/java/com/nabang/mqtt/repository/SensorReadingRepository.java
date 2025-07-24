package com.nabang.mqtt.repository;

import com.nabang.mqtt.entity.SensorReading;
import org.springframework.data.mongodb.repository.MongoRepository;

public interface SensorReadingRepository extends MongoRepository<SensorReading, String> {
}
