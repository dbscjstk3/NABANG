// src/main/java/com/subject1/airquality/config/AppConfig.java
package src.main.java.com.subject1.airquality.config;

import com.fasterxml.jackson.databind.ObjectMapper;
import org.springframework.boot.web.client.RestTemplateBuilder;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.http.MediaType;
import org.springframework.http.client.BufferingClientHttpRequestFactory;
import org.springframework.http.client.SimpleClientHttpRequestFactory;
import org.springframework.web.client.RestTemplate;

@Configuration
public class AppConfig {

    @Bean
    public RestTemplate restTemplate(RestTemplateBuilder builder) {
        // BufferingClientHttpRequestFactory를 쓰면 로깅 시 response body를 여러 번 읽을 수 있습니다.
        return builder
                .requestFactory(() ->
                        new BufferingClientHttpRequestFactory(new SimpleClientHttpRequestFactory()))
                .defaultHeader("Accept", MediaType.APPLICATION_JSON_VALUE)
                .build();
    }

    @Bean
    public ObjectMapper objectMapper() {
        return new ObjectMapper();
    }
}
