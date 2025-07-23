package com.nabang.mqtt.service;

import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.eclipse.paho.client.mqttv3.*;
import org.springframework.stereotype.Component;

import java.util.concurrent.Flow;
import java.util.concurrent.SubmissionPublisher;

@Slf4j
@RequiredArgsConstructor
@Component
public class MqttSubscriber implements MqttCallback {

    private MqttClient mqttClient;

    private final SubmissionPublisher<String> publisher = new SubmissionPublisher<>();

    public void subscribe(String topic, int qos) throws MqttException {
        mqttClient.subscribe(topic, qos);
        log.info("Subscribed to topic: {} wit QoS: {}", topic, qos);
        mqttClient.setCallback(this);
    }

    @Override
    public void connectionLost(Throwable cause) {
        log.warn("Connection lost: {}", cause.getMessage());
    }

    @Override
    public void messageArrived(String topic, MqttMessage mqttMessage) throws Exception {
        String receivedMessage = new String(mqttMessage.getPayload());
        log.info("Message received from topic {}: {}", topic, receivedMessage);
        publisher.submit(receivedMessage);
    }

    @Override
    public void deliveryComplete(IMqttDeliveryToken iMqttDeliveryToken) {

    }

    public void subscribeToMessages(Flow.Subscriber<String> subscriber) {
        publisher.subscribe(subscriber);
    }
}
