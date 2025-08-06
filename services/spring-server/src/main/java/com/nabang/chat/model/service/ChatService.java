package com.nabang.chat.model.service;

import com.nabang.chat.model.dto.ChatMessageDto;

public interface ChatService {
    ChatMessageDto save(ChatMessageDto chatMessageDto);
}
