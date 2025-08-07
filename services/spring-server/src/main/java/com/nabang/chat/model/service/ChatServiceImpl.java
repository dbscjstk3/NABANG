package com.nabang.chat.model.service;

import com.nabang.chat.model.dto.ChatMessageDto;
import lombok.extern.slf4j.Slf4j;
import org.springframework.stereotype.Service;

@Slf4j
@Service
public class ChatServiceImpl implements ChatService {

    @Override
    public ChatMessageDto save(ChatMessageDto chatMessageDto) {
        // TODO: 실제로 DB에 저장하고 싶으면 여기서 처리
        log.info("✅ 메시지 저장 (모의): {}: {}", chatMessageDto.getSender(), chatMessageDto.getMessage());
        return chatMessageDto;
    }
}