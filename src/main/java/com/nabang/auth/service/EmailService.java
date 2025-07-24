package com.nabang.auth.service;

import jakarta.mail.MessagingException;
import jakarta.mail.internet.MimeMessage;
import jakarta.transaction.Transactional;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.mail.javamail.JavaMailSender;
import org.springframework.mail.javamail.MimeMessageHelper;
import org.springframework.stereotype.Service;

import java.util.Random;

@Slf4j
@Service
@Transactional
@RequiredArgsConstructor
public class EmailService {

    private final JavaMailSender emailSender;


    public void sendMail(String to, String title, String content) throws MessagingException {
        MimeMessage message = emailSender.createMimeMessage();
        MimeMessageHelper helper = new MimeMessageHelper(message, true, "UTF-8");

        helper.setTo(to);
        helper.setSubject(title);
        helper.setText(content, true);

        emailSender.send(message);
    }

    public void sendVerificationCode(String to, String title, String verificationCode) throws MessagingException {

        String htmlContent =
                "<div style='font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto;'>" +
                        "<h2 style='color: #333;'>이메일 인증 번호</h2>" +
                        "<p>안녕하세요, 나방 서비스에 가입해 주셔서 감사합니다.</p>" +
                        "<p>아래 인증 번호를 입력하여 이메일 인증을 완료해 주세요:</p>" +
                        "<div style='background-color: #f5f5f5; padding: 15px; font-size: 24px; font-weight: bold; letter-spacing: 3px; text-align: center; margin: 20px 0;'>" +
                        verificationCode +
                        "</div>" +
                        "<p>이 인증 번호는 10분 동안 유효합니다.</p>" +
                        "<p>감사합니다.</p>" +
                        "<p>나방 팀</p>" +
                        "</div>";


        sendMail(to, title, htmlContent);
    }
}
