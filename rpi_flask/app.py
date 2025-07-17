from flask import Flask, render_template, request
import requests
from datetime import datetime
import xmltodict
import time
from RPLCD.i2c import CharLCD
import threading

I2C_ADDR = 0x27
lcd = CharLCD('PCF8574', I2C_ADDR, port=1)

app = Flask(__name__)

# 공공 데이터 API 설정
API_KEY = 'gYjEoz4VSvkJcBh/N/h9S5bfJiEpr9RW+vHbJrvTBq8IqZXAWd+A4FmcQ66j0nfTpO97RmdKFLQHuRm1GpAroA=='
API_URL = 'http://apis.data.go.kr/1360000/VilageFcstInfoService_2.0/getUltraSrtFcst'

def today_string():
    return datetime.now().strftime("%Y%m%d")

def forecast_base_time():
    now = datetime.now()
    base_hour = now.hour if now.minute >= 45 else (now.hour - 1) % 24
    return f"{base_hour:02}30"

def fetch_weather():
    params = {
        'serviceKey': API_KEY,
        'pageNo': '1',
        'numOfRows': '1000',
        'dataType': 'XML',
        'base_date': today_string(),
        'base_time': forecast_base_time(),
        'nx': '55',
        'ny': '127'
    }

    response = requests.get(API_URL, params=params)
    data_dict = xmltodict.parse(response.text)

    weather_info = {}
    for item in data_dict['response']['body']['items']['item']:
        category = item['category']
        value = item['fcstValue']
        if category == 'T1H':
            weather_info['temp'] = value
        elif category == 'REH':
            weather_info['humidity'] = value
        elif category == 'SKY':
            weather_info['sky'] = value
        elif category == 'PTY':
            weather_info['precip'] = value

    return weather_info

def interpret_weather(info):
    text = "현재 서울의 날씨: "
    sky = info.get('sky')
    pty = info.get('precip')

    if pty == '0':
        text += {'1': '맑음', '3': '구름많음', '4': '흐림'}.get(sky, '알 수 없음')
    else:
        text += {
            '1': '비', '2': '비/눈', '3': '눈', '5': '빗방울',
            '6': '빗방울과 눈', '7': '눈날림'
        }.get(pty, '알 수 없음')

    text += f"\n온도: {info.get('temp', '?')}ºC\n습도: {info.get('humidity', '?')}%"
    return text

@app.route('/')
def index():
    return render_template("index.html", weather=None)

@app.route('/weather', methods=['POST'])
def get_weather():
    try:
        info = fetch_weather()
        output = interpret_weather(info)
    except Exception as e:
        output = f"오류가 발생했습니다: {e}"
    return render_template("index.html", weather=output)

@app.route('/lcd', methods=['POST'])
def control_lcd():
    lcd.write_string("aIoT Weather LCD")

    def auto_clear():
        time.sleep(5)
        lcd.clear()

    threading.Thread(target=auto_clear).start()
    return render_template("index.html", weather="LCD에 출력 완료!")

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=1234, debug=True)
