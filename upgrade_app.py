from flask import Flask, render_template, request
import requests
from datetime import datetime
import xmltodict
import time
from RPLCD.i2c import CharLCD
import threading
import logging

# --- 설정 ---
# 로깅 설정
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

# 하드웨어 설정 (변경하지 않음)
I2C_ADDR = 0x27
try
    lcd = CharLCD('PCF8574', I2C_ADDR, port=1)
    lcd.clear()
    LCD_ENABLED = True
except Exception as e
    logging.warning(fLCD를 초기화할 수 없습니다 {e}. LCD 관련 기능이 비활성화됩니다.)
    LCD_ENABLED = False

# API 및 날씨 설정
CONFIG = {
    'service_key' 'gYjEoz4VSvkJcBhNh9S5bfJiEpr9RW+vHbJrvTBq8IqZXAWd+A4FmcQ66j0nfTpO97RmdKFLQHuRm1GpAroA==',
    'base_url' 'httpapis.data.go.kr1360000VilageFcstInfoService_2.0getUltraSrtFcst',
    'nx' '55',  # 서울특별시 X 좌표
    'ny' '127'  # 서울특별시 Y 좌표
}

# 날씨 코드 매핑
WEATHER_MAP = {
    'SKY' {'1' '맑음', '3' '구름많음', '4' '흐림'},
    'PTY' {'0' '없음', '1' '비', '2' '비눈', '3' '눈', '5' '빗방울', '6' '빗방울눈날림', '7' '눈날림'}
}

app = Flask(__name__)

# --- 헬퍼 함수 ---
def get_base_time()
    API 요청에 사용할 기준 날짜와 시간을 생성합니다.
    now = datetime.now()
    # API는 매시 45분 이후에 데이터 생성, 안정적으로 45분 이전에는 이전 시간 데이터 사용
    if now.minute  45
        hour = now.hour - 1 if now.hour  0 else 23
    else
        hour = now.hour
    
    base_date = now.strftime('%Y%m%d')
    base_time = f{hour02d}30
    return base_date, base_time

def get_weather_data()
    기상청 API를 호출하여 날씨 데이터를 가져옵니다.
    base_date, base_time = get_base_time()
    params = {
        'serviceKey' CONFIG['service_key'],
        'pageNo' '1',
        'numOfRows' '1000',
        'dataType' 'XML',
        'base_date' base_date,
        'base_time' base_time,
        'nx' CONFIG['nx'],
        'ny' CONFIG['ny']
    }

    try
        res = requests.get(CONFIG['base_url'], params=params, timeout=10)
        res.raise_for_status()  # 200 OK가 아니면 예외 발생
        
        # XML을 파싱하여 필요한 데이터 추출
        dict_data = xmltodict.parse(res.text)
        items = dict_data['response']['body']['items']['item']
        
        weather = {}
        for item in items
            category = item.get('category')
            value = item.get('fcstValue')
            if category == 'T1H'
                weather['tmp'] = value
            elif category == 'REH'
                weather['hum'] = value
            elif category == 'SKY'
                weather['sky'] = value
            elif category == 'PTY'
                weather['pty'] = value
        
        # 필수 데이터가 모두 있는지 확인
        if not all(k in weather for k in ['tmp', 'hum', 'sky', 'pty'])
            raise ValueError(API 응답에서 필수 날씨 데이터를 찾을 수 없습니다.)

        return weather

    except requests.exceptions.RequestException as e
        logging.error(fAPI 요청 실패 {e})
        raise ConnectionError(f날씨 정보를 가져오는 데 실패했습니다 (API 요청 오류).)
    except (xmltodict.expat.ExpatError, KeyError, TypeError) as e
        logging.error(fAPI 응답 파싱 실패 {e})
        raise ValueError(날씨 정보의 형식이 올바르지 않습니다 (API 응답 파싱 오류).)

def format_weather_for_web(data)
    웹 페이지에 표시할 형식으로 날씨 문자열을 만듭니다.
    sky_code = data.get('sky', '')
    pty_code = data.get('pty', '')
    
    if pty_code != '0'
        status = WEATHER_MAP['PTY'].get(pty_code, '알 수 없음')
    else
        status = WEATHER_MAP['SKY'].get(sky_code, '알 수 없음')
        
    return (
        f서울 날씨 {status}n
        f온도 {data.get('tmp', '')}°Cn
        f습도 {data.get('hum', '')}%
    )

def format_weather_for_lcd(data)
    LCD에 표시할 형식으로 날씨 문자열을 만듭니다.
    temp = data.get('tmp', '')
    hum = data.get('hum', '')
    sky_code = data.get('sky', '')
    pty_code = data.get('pty', '')

    if pty_code != '0'
        status = WEATHER_MAP['PTY'].get(pty_code, 'NA')
    else
        status = WEATHER_MAP['SKY'].get(sky_code, 'NA')

    line1 = fT{temp}C  H{hum}%
    line2 = fSky {status}
    return line1, line2

# --- Flask 라우트 ---
@app.route('')
def index()
    메인 페이지를 렌더링합니다.
    return render_template(index.html, weather_result=None)

@app.route('weather', methods=['POST'])
def weather_route()
    날씨 정보를 조회하여 웹 페이지에 표시합니다.
    try
        weather_data = get_weather_data()
        result = format_weather_for_web(weather_data)
    except Exception as e
        result = f오류 발생 {e}
    return render_template(index.html, weather_result=result)

@app.route('lcd', methods=['POST'])
def lcd_route()
    LCD에 날씨 정보를 표시합니다.
    if not LCD_ENABLED
        return render_template(index.html, weather_result=LCD가 연결되지 않았습니다.)

    def display_on_lcd()
        백그라운드 스레드에서 LCD를 제어하는 함수.
        try
            weather_data = get_weather_data()
            line1, line2 = format_weather_for_lcd(weather_data)
            
            lcd.clear()
            lcd.write_string(line1)
            lcd.crlf()
            lcd.write_string(line2)

            time.sleep(5)  # 5초간 날씨 정보 표시
        except Exception as e
            lcd.clear()
            lcd.write_string(Error)
            lcd.crlf()
            lcd.write_string(Check logs)
            logging.error(fLCD 출력 중 오류 {e})
            time.sleep(3)
        finally
            if LCD_ENABLED
                lcd.clear()

    threading.Thread(target=display_on_lcd).start()
    return render_template(index.html, weather_result=LCD에 날씨 정보를 표시합니다.)

if __name__ == '__main__'
    app.run(host='0.0.0.0', port=1234, debug=True)