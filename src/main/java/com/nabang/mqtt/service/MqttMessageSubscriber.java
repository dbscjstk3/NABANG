package com.nabang.mqtt.service;

import lombok.extern.slf4j.Slf4j;

import java.util.concurrent.Flow;

@Slf4j
public class MqttMessageSubscriber implements Flow.Subscriber<String> {

    private Flow.Subscription subscription;

    private final java.util.function.Consumer<String> messageConsumer;

    public MqttMessageSubscriber(java.util.function.Consumer<String> messageConsumer) {
        this.messageConsumer = messageConsumer;
    }

    @Override
    public void onSubscribe(Flow.Subscription subscription) {
        this.subscription = subscription;
        subscription.request(1);
        log.info("Subscribed to the message stream");
    }

    @Override
    public void onNext(String item) {
        log.info("Message received: {}", item);
        messageConsumer.accept(item);
        subscription.request(1);
    }

    @Override
    public void onError(Throwable throwable) {
        log.error("Erro occurred: {}", throwable.getMessage(), throwable);
    }

    @Override
    public void onComplete() {
        log.info("Message stream complete");
    }
}
