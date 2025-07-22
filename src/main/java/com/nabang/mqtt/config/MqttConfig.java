package com.nabang.mqtt.config;

import lombok.extern.slf4j.Slf4j;
import org.eclipse.paho.client.mqttv3.*;
import org.eclipse.paho.client.mqttv3.persist.MemoryPersistence;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;

@Slf4j
@Configuration
public class MqttConfig {

    @Value("${MQTT_SERVER}")
    private String BROKER_URL;

    @Value("${MQTT_CLIENT_ID}")
    private String CLIENT_ID;

    @Value("${MQTT_USER_NAME}")
    private String USERNAME;

    @Value("${MQTT_USER_PASSWORD}")
    private String PASSWORD;


    @Bean
    public MqttClient mqttClient() throws MqttException {
        MqttConnectOptions options = new MqttConnectOptions();
        options.setCleanSession(true);
        options.setKeepAliveInterval(30);
        options.setConnectionTimeout(10);
        options.setUserName(USERNAME);
        options.setPassword(PASSWORD.toCharArray());

        MqttClient client = new MqttClient(BROKER_URL, CLIENT_ID, new MemoryPersistence());
        client.connect(options);
        client.setCallback(new MqttCallback() {
            @Override
            public void connectionLost(Throwable throwable) {
                log.error("MQTT 연결 끊어짐: {}", throwable.getMessage());
            }

            @Override
            public void messageArrived(String s, MqttMessage mqttMessage) throws Exception {

            }

            @Override
            public void deliveryComplete(IMqttDeliveryToken iMqttDeliveryToken) {

            }
        });

        return client;
    }
}
