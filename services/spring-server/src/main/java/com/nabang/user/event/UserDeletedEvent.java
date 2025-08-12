package com.nabang.user.event;

import lombok.Value;

@Value
public class UserDeletedEvent {
    Long userId;
    String deviceId;
}
