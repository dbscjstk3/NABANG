package com.nabang.userTier.stream;

import com.nabang.device.service.DeviceMappingService;
import com.nabang.userTier.service.UserTierService;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.beans.factory.InitializingBean;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.context.annotation.Configuration;
import org.springframework.data.redis.connection.stream.*;
import org.springframework.data.redis.core.StringRedisTemplate;
import org.springframework.data.redis.stream.StreamMessageListenerContainer;
import org.springframework.data.redis.stream.Subscription;

import java.time.Duration;
import java.util.Map;

@Slf4j
@Configuration
@RequiredArgsConstructor
public class StudyMinutesConsumer implements InitializingBean {

    @Value("${nabang.redis.stream.study-minutes:study_minutes}")
    private String streamKey;

    @Value("${nabang.redis.stream.group:study-minutes-g}")
    private String group;

    @Value("${nabang.instance-id:consumer-1}")
    private String instanceId;

    private final StringRedisTemplate redis;
    private final UserTierService userTierService;
    private final DeviceMappingService deviceMappingService;

    private Subscription subscription;

    @Override
    public void afterPropertiesSet() {
        // 그룹 생성(이미 있으면 무시)
        try {
            redis.opsForStream().createGroup(streamKey, ReadOffset.latest(), group);
            log.info("[Stream] 그룹 생성: {} on {}", group, streamKey);
        } catch (Exception e) {
            log.info("[Stream] 그룹 이미 존재하거나 생성 실패: {}", e.getMessage());
        }

        var options = StreamMessageListenerContainer.StreamMessageListenerContainerOptions
                .<String, MapRecord<String, String, String>>builder()
                .pollTimeout(Duration.ofSeconds(1))
                .build();

        var container = StreamMessageListenerContainer.create(redis.getRequiredConnectionFactory(), options);
        this.subscription = container.receive(Consumer.from(group, instanceId),
                StreamOffset.create(streamKey, ReadOffset.lastConsumed()),
                message -> {
                    try {
                        Map<String, String> f = message.getValue();
                        String deviceId    = f.getOrDefault("device_id", "");
                        String deltaStr    = f.getOrDefault("delta_minutes", "0");
                        String minuteTs    = f.getOrDefault("minute_ts", "");

                        int delta = Integer.parseInt(deltaStr);

                        Long userId = deviceMappingService.getUserIdForDevice(deviceId);
                        userTierService.addStudyMinutesIdempotent(userId, delta, minuteTs);

                        // 성공 시 ACK
                        redis.opsForStream().acknowledge(streamKey, group, message.getId());
                    } catch (Exception ex) {
                        log.warn("[Stream] 처리 실패: id={}, err={}", message.getId(), ex.getMessage());
                        // 실패 시 ack하지 않으면 pending으로 남음 → 재처리(or DLQ 전략 추가 가능)
                    }
                });

        container.start();
        log.info("[Stream] study_minutes 컨슈머 시작: group={}, consumer={}", group, instanceId);
    }
}