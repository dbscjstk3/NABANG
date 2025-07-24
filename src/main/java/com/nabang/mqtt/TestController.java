package com.nabang.mqtt;

import com.nabang.mqtt.service.MqttPublishService;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/test")
@RequiredArgsConstructor
public class TestController {

    private final MqttPublishService mqttPublishService;

    @PostMapping("/send")
    public String sendTestMessage() {
        mqttPublishService.publish("test/message", "Hello, World!");
        return "success";
    }
}
