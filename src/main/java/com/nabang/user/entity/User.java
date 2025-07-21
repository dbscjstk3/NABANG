package com.nabang.user.entity;

import jakarta.persistence.*;
import jakarta.validation.constraints.Email;
import jakarta.validation.constraints.NotBlank;
import lombok.Getter;
import lombok.Setter;

import java.time.LocalDateTime;

@Entity
@Getter
@Setter
public class User {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @NotBlank
    @Email
    @Column(nullable = false, unique = true, updatable = false)
    private String email;

    @NotBlank
    @Column(nullable = false, updatable = true)
    private String password;

    @NotBlank
    @Column(nullable = false, unique = true, updatable = true)
    private String nickname;

    @Column(nullable = false)
    private LocalDateTime regDate;
}