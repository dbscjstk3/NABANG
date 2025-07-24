package com.nabang.mqtt.config;

import lombok.extern.slf4j.Slf4j;
import org.eclipse.paho.client.mqttv3.*;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.integration.annotation.ServiceActivator;
import org.springframework.integration.channel.DirectChannel;
import org.springframework.integration.config.EnableIntegration;
import org.springframework.integration.core.MessageProducer;
import org.springframework.integration.mqtt.inbound.MqttPahoMessageDrivenChannelAdapter;
import org.springframework.integration.mqtt.outbound.MqttPahoMessageHandler;
import org.springframework.integration.mqtt.support.DefaultPahoMessageConverter;
import org.springframework.messaging.MessageChannel;
import org.springframework.messaging.MessageHandler;
import org.springframework.messaging.support.ErrorMessage;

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

    @Value("${mqtt.topics:sensor/+/tmp,sensor/+/humidity,device/+/status}")
    private String[] inboundTopics;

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

    @Bean
    public MessageChannel mqttInputChannel() {
        return new DirectChannel();
    }

    @Bean
    public MessageChannel mqttErrorChannel() {
        return new DirectChannel();
    }

    @Bean
    public MessageProducer inbound() {
        String serverUri = "tcp://" + hostname + ":" + port;
        MqttPahoMessageDrivenChannelAdapter adapter =
                new MqttPahoMessageDrivenChannelAdapter(serverUri, clientId + "-inbound", inboundTopics);

        adapter.setCompletionTimeout(5000);
        adapter.setConverter(new DefaultPahoMessageConverter());
        adapter.setQos(1);
        adapter.setOutputChannel(mqttInputChannel());
        adapter.setErrorChannelName("mqttErrorChannel");

        log.info("MQTT Inbound Channel Created - Topic: {}", (Object) inboundTopics);
        return adapter;
    }

    @ServiceActivator(inputChannel = "mqttErrorChannel")
    public void handleMqttError(ErrorMessage errorMessage) {
        log.error("MQTT client error: {}", errorMessage.getPayload().getMessage());

        Throwable error = errorMessage.getPayload();
        if (error instanceof MqttException) {
            log.error("[ERROR] MQTT 연결 문제 - 브로커 상태 확인 필요");
        } else if (error.getCause() instanceof java.net.SocketTimeoutException) {
            log.error("[ERROR] 네트워크 타임아웃 - 네트워크 상태 확인 필요");
        }
    }

    // outbound 설정

    @Bean
    public MessageChannel mqttOutboundChannel() {
        return new DirectChannel();
    }

    @Bean
    @ServiceActivator(inputChannel = "mqttOutboundChannel")
    public MessageHandler mqttOutbound() {
        String serverUri = "tcp://" + hostname + ":" + port;
        MqttPahoMessageHandler messageHandler = new MqttPahoMessageHandler(
                serverUri, clientId + "-outbound");

        messageHandler.setAsync(true);
        messageHandler.setDefaultQos(1);
        messageHandler.setDefaultRetained(false);

        return messageHandler;
    }
}
