package com.nabang.chat.controller;

import com.nabang.chat.model.dto.ChatMessageDto;
import com.nabang.chat.model.service.ChatServiceImpl;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.messaging.handler.annotation.DestinationVariable;
import org.springframework.messaging.handler.annotation.MessageMapping;
import org.springframework.messaging.handler.annotation.Payload;
import org.springframework.messaging.handler.annotation.SendTo;
import org.springframework.stereotype.Controller;

@Slf4j
@Controller
@RequiredArgsConstructor
public class ChatController {

    private final ChatServiceImpl chatServiceImpl;

    @MessageMapping("/chat/send/{roomId}")
    @SendTo("/sub/chat/room/{roomId}")
    public ChatMessageDto sendMessage(@DestinationVariable Long roomId,
                                      @Payload ChatMessageDto chatMessage) {
        log.info("💬 채팅 수신 - roomId={}, sender={}, message={}",
                roomId, chatMessage.getSender(), chatMessage.getMessage());

        // roomId 세팅이 안되어 있으면 설정 (예외 방지)
        chatMessage.setRoomId(roomId);

        // 저장 로직이 있으면 ChatService로 위임
        return chatServiceImpl.save(chatMessage);
    }
}
