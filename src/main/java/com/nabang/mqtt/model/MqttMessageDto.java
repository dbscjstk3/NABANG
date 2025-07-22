package com.nabang.mqtt.model;

import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Size;
import lombok.Getter;

@Getter
public class MqttMessageDto {

    @NotNull
    @Size(min = 1, max = 255)
    private String topic;

    @NotNull
    @Size(min = 1, max = 255)
    private String message;

    @NotNull
    private Boolean retained;

    @NotNull
    private Integer qos;

    public void changeTopic(String topic) {
        this.topic = topic;
    }

    public void changeMessage(String message) {
        this.message = message;
    }

    public void changeRetained(Boolean retained) {
        this.retained = retained;
    }

    public void changeQos(Integer qos) {
        this.qos = qos;
    }

}
