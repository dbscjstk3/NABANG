package com.subject1.airquality.service;

import com.subject1.airquality.model.AirQualityData;
import com.pi4j.Pi4J;
import com.pi4j.context.Context;
import com.pi4j.io.gpio.digital.DigitalOutput;
import lombok.extern.slf4j.Slf4j;
import org.springframework.stereotype.Service;

@Service
@Slf4j
public class RaspberryPiService {

    private Context pi4j;
    private DigitalOutput redLed;
    private DigitalOutput yellowLed;
    private DigitalOutput greenLed;

    public RaspberryPiService() {
        try {
            pi4j = Pi4J.newAutoContext();

            // LED 핀 설정 (GPIO 핀 번호에 따라 수정)
            redLed = pi4j.create(DigitalOutput.newConfigBuilder(pi4j)
                    .id("red-led")
                    .name("Red LED")
                    .address(18)
                    .build());

            yellowLed = pi4j.create(DigitalOutput.newConfigBuilder(pi4j)
                    .id("yellow-led")
                    .name("Yellow LED")
                    .address(19)
                    .build());

            greenLed = pi4j.create(DigitalOutput.newConfigBuilder(pi4j)
                    .id("green-led")
                    .name("Green LED")
                    .address(20)
                    .build());

        } catch (Exception e) {
            log.warn("라즈베리파이 초기화 실패 (개발 환경에서는 정상)", e);
        }
    }

    public void displayAirQuality(AirQualityData data) {
        if (pi4j == null) {
            log.info("라즈베리파이 환경이 아닙니다. 콘솔에 출력합니다.");
            displayOnConsole(data);
            return;
        }

        try {
            // 모든 LED 끄기 - DigitalState.LOW 대신 false 사용
            redLed.setState(false);
            yellowLed.setState(false);
            greenLed.setState(false);

            // 대기질 상태에 따라 LED 점등 - DigitalState.HIGH 대신 true 사용
            String khaiGrade = data.getKhaiGrade();
            switch (khaiGrade) {
                case "1": // 좋음
                    greenLed.setState(true);
                    break;
                case "2": // 보통
                    yellowLed.setState(true);
                    break;
                case "3": // 나쁨
                case "4": // 매우나쁨
                    redLed.setState(true);
                    break;
            }

            log.info("라즈베리파이 LED 상태 업데이트: {}", khaiGrade);

        } catch (Exception e) {
            log.error("라즈베리파이 LED 제어 오류", e);
        }
    }

    private void displayOnConsole(AirQualityData data) {
        System.out.println("=== 대기질 정보 ===");
        System.out.println("측정소: " + data.getStationName());
        System.out.println("측정시간: " + data.getDataTime());
        System.out.println("통합대기환경지수: " + data.getKhaiValue() + " (" + getGradeText(data.getKhaiGrade()) + ")");
        System.out.println("미세먼지(PM10): " + data.getPm10Value() + " (" + getGradeText(data.getPm10Grade()) + ")");
        System.out.println("초미세먼지(PM2.5): " + data.getPm25Value() + " (" + getGradeText(data.getPm25Grade()) + ")");
        System.out.println("==================");
    }

    private String getGradeText(String grade) {
        switch (grade) {
            case "1": return "좋음";
            case "2": return "보통";
            case "3": return "나쁨";
            case "4": return "매우나쁨";
            default: return "알 수 없음";
        }
    }
}
