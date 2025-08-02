package com.nabang.auth.controller;

import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/spring/admin")
public class AdminContoller {

    @GetMapping("/")
    public String admin() {
        return "admin";
    }
}
