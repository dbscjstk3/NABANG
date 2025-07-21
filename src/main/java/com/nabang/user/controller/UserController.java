package com.nabang.user.controller;

import com.nabang.user.entity.User;
import com.nabang.user.service.UserService;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequiredArgsConstructor
@RequestMapping("/api/user")
public class UserController {

    private final UserService userService;

    @PostMapping
    public User createUser(User user) {
        return userService.save(user);
    }

    @GetMapping("/email")
    public User findByEmail(String email) {
        return userService.findByEmail(email);
    }
}
