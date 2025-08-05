package com.nabang;

import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;
import org.springframework.cloud.openfeign.EnableFeignClients;

@SpringBootApplication
@EnableFeignClients
public class NabangApplication {

	public static void main(String[] args) {
		SpringApplication.run(NabangApplication.class, args);
	}

}
