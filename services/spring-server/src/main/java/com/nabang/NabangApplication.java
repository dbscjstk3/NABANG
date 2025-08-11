package com.nabang;

import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;
import org.springframework.boot.autoconfigure.data.redis.RedisRepositoriesAutoConfiguration;
import org.springframework.cloud.openfeign.EnableFeignClients;

@SpringBootApplication(
		exclude = RedisRepositoriesAutoConfiguration.class
)
@EnableFeignClients(basePackages = {
		"com.nabang.ranking.client",
		"com.nabang.summary.client"
})
public class NabangApplication {

	public static void main(String[] args) {
		SpringApplication.run(NabangApplication.class, args);
	}

}
