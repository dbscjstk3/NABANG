package com.nabang.userLiveLog.alert.entity;

import jakarta.persistence.Id;
import lombok.Builder;
import lombok.Data;
import org.springframework.data.mongodb.core.mapping.Document;

import java.time.Instant;

@Document(collection = "alerts")
@Data
@Builder
public class Alert {

    @Id
    private String id;
    private int deviceId;
    private String userId;
    private String alertType;
    private String message;
    private double concentration;
    private Instant timestamp;
    private double studyDuration;
}
