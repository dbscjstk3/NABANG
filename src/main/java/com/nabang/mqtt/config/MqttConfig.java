package com.nabang.mqtt.config;

import lombok.extern.slf4j.Slf4j;
import org.eclipse.paho.client.mqttv3.*;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.integration.channel.DirectChannel;
import org.springframework.integration.config.EnableIntegration;
import org.springframework.integration.core.MessageProducer;
import org.springframework.integration.mqtt.inbound.MqttPahoMessageDrivenChannelAdapter;
import org.springframework.integration.mqtt.support.DefaultPahoMessageConverter;
import org.springframework.messaging.MessageChannel;


@Slf4j
@Configuration
@EnableIntegration
public class MqttConfig {

    @Value("${mqtt.hostname:localhost}")
    private String hostname;

    @Value("${mqtt.clientId:spring-mqtt-client}")
    private String clientId;

    @Value("${mqtt.port:1883}")
    private int port;

    @Value("${mqtt.topics:sensor/+/data,device/+/status}")
    private String[] topics;

    @Bean
    public MqttConnectOptions mqttConnectOptions() {
        MqttConnectOptions options =  new MqttConnectOptions();
        options.setCleanSession(false);
        options.setKeepAliveInterval(60);
        options.setConnectionTimeout(30);
        options.setMaxReconnectDelay(10000);
        options.setAutomaticReconnect(true);
        return options;
    }
    
    // 재시도 로직 염두하기
    @Bean
    public IMqttClient mqttClient() throws MqttException {
        IMqttClient mqttClient = new MqttClient("tcp://" + hostname + ":" + port, clientId);

        try {
            mqttClient.connect(mqttConnectOptions());
            log.info("MQTT client connected: {}", mqttClient.getServerURI());
            return mqttClient;
        } catch (MqttException e) {
            log.error("MQTT client connect error: {}", e.getMessage());
            throw e;
        }

    }

    @Bean
    public MessageChannel mqttInputChannel() {
        return new DirectChannel();
    }

    @Bean
    public MessageProducer inbound() {
        String serverUrl = "tcp://" + hostname + ":" + port;

        MqttPahoMessageDrivenChannelAdapter adapter =
                new MqttPahoMessageDrivenChannelAdapter(serverUrl, clientId, topics);

        adapter.setCompletionTimeout(5000);
        adapter.setConverter(new DefaultPahoMessageConverter());
        adapter.setQos(1);
        adapter.setOutputChannel(mqttInputChannel());

        return adapter;
    }

}
