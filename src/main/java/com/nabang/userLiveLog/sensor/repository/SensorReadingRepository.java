package com.nabang.userLiveLog.sensor.repository;

import com.nabang.userLiveLog.sensor.entity.SensorReading;
import org.springframework.data.mongodb.repository.MongoRepository;

public interface SensorReadingRepository extends MongoRepository<SensorReading, String> {
}
