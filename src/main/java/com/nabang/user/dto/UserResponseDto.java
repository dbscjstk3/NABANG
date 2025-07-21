package com.nabang.user.dto;

import lombok.Getter;
import lombok.Setter;

import java.time.LocalDate;
import java.time.LocalDateTime;

@Getter
@Setter
public class UserResponseDto {

    private Long id;
    private String email;
    private String nickname;
    private LocalDateTime regDate;
}
