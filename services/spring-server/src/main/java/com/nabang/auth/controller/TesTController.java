package com.nabang.auth.controller;

import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/spring/test")
@RequiredArgsConstructor
public class TesTController {

    @GetMapping("/")
    public String test() {
        return "Test successful!";
    }
}
