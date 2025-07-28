package com.nabang.mqtt.repository;

import com.nabang.mqtt.entity.Alert;
import org.springframework.data.mongodb.repository.MongoRepository;
import org.springframework.stereotype.Repository;

import java.util.List;

@Repository
public class AlertRepository extends MongoRepository<Alert, String> {

}
