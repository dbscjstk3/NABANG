package com.nabang.user.controller;

import com.nabang.user.dto.UserCreateDto;
import com.nabang.user.dto.UserResponseDto;
import com.nabang.user.dto.UserUpdateDto;
import com.nabang.user.entity.User;
import com.nabang.user.service.UserService;
import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

@RestController
@RequiredArgsConstructor
@RequestMapping("/api/user")
public class UserController {

    private final UserService userService;

    @PostMapping
    public ResponseEntity<?> createUser(@Valid @RequestBody UserCreateDto userDto) {
        if (userService.ifExists(userDto.getEmail())) {
            return ResponseEntity.badRequest().body("이미 사용중인 이메일입니다.");
        }

        User user = new User();
        user.setEmail(userDto.getEmail());
        user.setPassword(userDto.getPassword());
        user.setNickname(userDto.getNickname());

        User createdUser = userService.save(user);
        
        UserResponseDto responseDto = new UserResponseDto();
        responseDto.setId(createdUser.getId());
        responseDto.setEmail(createdUser.getEmail());
        responseDto.setNickname(createdUser.getNickname());
        responseDto.setRegDate(createdUser.getRegDate());
        
        return ResponseEntity
                .status(HttpStatus.CREATED)
                .body(responseDto);
    }

    @GetMapping("/{email}")
    public ResponseEntity<?> getUserByEmail(@PathVariable String email) {
        return userService.findByEmail(email)
                .map(user -> {
                    UserResponseDto responseDto = new UserResponseDto();
                    responseDto.setId(user.getId());
                    responseDto.setEmail(user.getEmail());
                    responseDto.setNickname(user.getNickname());
                    responseDto.setRegDate(user.getRegDate());
                    return ResponseEntity.ok(responseDto);
                })
                .orElse(ResponseEntity.notFound().build());
    }

    @PutMapping("/{id}")
    public ResponseEntity<?> updateUser(@PathVariable Long id, @Valid @RequestBody UserUpdateDto userDto) {
        User user = new User();
        user.setNickname(userDto.getNickname());
        if (userDto.getPassword() != null && !userDto.getPassword().isEmpty()) {
            user.setPassword(userDto.getPassword());
        }

        boolean updated = userService.updateUser(id, user);
        if (updated) {
            return ResponseEntity.ok().body("사용자 정보가 업데이트되었습니다.");
        } else {
            return ResponseEntity.notFound().build();
        }
    }

    @DeleteMapping("/{id}")
    public ResponseEntity<?> deleteUser(@PathVariable Long id) {
        boolean deleted = userService.deleteUser(id);
        if (deleted) {
            return ResponseEntity.ok().body("사용자가 삭제되었습니다.");
        } else {
            return ResponseEntity.notFound().build();
        }
    }

}