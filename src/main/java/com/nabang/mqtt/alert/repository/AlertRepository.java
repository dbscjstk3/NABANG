package com.nabang.mqtt.alert.repository;

import com.nabang.mqtt.alert.entity.Alert;
import org.springframework.data.mongodb.repository.MongoRepository;
import org.springframework.stereotype.Repository;

@Repository
public interface AlertRepository extends MongoRepository<Alert, String> {

}
