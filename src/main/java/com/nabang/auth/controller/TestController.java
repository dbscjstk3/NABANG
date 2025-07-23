package com.nabang.auth.controller;

import com.nabang.user.entity.User;
import lombok.Getter;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api/test")
@RequiredArgsConstructor
public class TestController {

    @GetMapping("/main")
    public String test() {
        return "Test successful!";
    }

    @GetMapping("/user")
    public String user() {
        return "user";
    }
}
