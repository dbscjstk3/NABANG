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
import org.springframework.integration.mqtt.core.DefaultMqttPahoClientFactory;
import org.springframework.integration.mqtt.inbound.MqttPahoMessageDrivenChannelAdapter;
import org.springframework.integration.mqtt.support.DefaultPahoMessageConverter;
import org.springframework.messaging.MessageChannel;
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
    private String[] topics;

    @Bean
    public MqttConnectOptions mqttConnectOptions() {
        MqttConnectOptions options =  new MqttConnectOptions();
        options.setCleanSession(false);
        options.setKeepAliveInterval(60);
        options.setConnectionTimeout(30);
        options.setMaxReconnectDelay(10000);
        options.setAutomaticReconnect(true);

        options.setServerURIs(new String[]{"tcp://" + hostname + ":" + port});
        return options;
    }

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
    public DefaultMqttPahoClientFactory mqttClientFactory() {
        DefaultMqttPahoClientFactory factory = new DefaultMqttPahoClientFactory();
        factory.setConnectionOptions(mqttConnectOptions());
        return factory;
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
        MqttPahoMessageDrivenChannelAdapter adapter =
                new MqttPahoMessageDrivenChannelAdapter(clientId, mqttClientFactory(), topics);

        adapter.setCompletionTimeout(5000);
        adapter.setConverter(new DefaultPahoMessageConverter());
        adapter.setQos(1);
        adapter.setOutputChannel(mqttInputChannel());
        adapter.setErrorChannelName("mqttErrorChannel");

        return adapter;
    }

    @ServiceActivator(inputChannel = "mqttErrorChannel")
    public void handleMqttError(ErrorMessage errorMessage) {
        log.error("MQTT client error: {}", errorMessage.getPayload().getMessage());
    }

}
