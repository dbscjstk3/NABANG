package com.nabang;

import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;
import org.springframework.integration.config.EnableIntegration;

@SpringBootApplication
@EnableIntegration
public class NabangApplication {

	public static void main(String[] args) {
		SpringApplication.run(NabangApplication.class, args);
	}

}
