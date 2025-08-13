package com.nabang.user.event;

import lombok.Value;

import java.util.List;

@Value
public class UserDeletedEvent {
    Long userId;
    List<String> deviceIds;
}

