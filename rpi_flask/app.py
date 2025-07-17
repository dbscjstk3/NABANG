from flask import Flask, render_template, request
import requests
from datetime import datetime
import xmltodict
import time
from RPLCD.i2c import CharLCD
import threading

I2C_ADDR = 0x27
lcd = CharLCD('PCF8574', I2C_ADDR, port = 1)

app = Flask(__name__)

# API Key와 고정 파라미터
SERVICE_KEY = 'gYjEoz4VSvkJcBh/N/h9S5bfJiEpr9RW+vHbJrvTBq8IqZXAWd+A4FmcQ66j0nfTpO97RmdKFLQHuRm1GpAroA=='
BASE_URL = 'http://apis.data.go.kr/1360000/VilageFcstInfoService_2.0/getUltraSrtFcst'

def get_current_date_string():
    return datetime.now().strftime("%Y%m%d")

def get_current_hour_string():
    now = datetime.now()
    if now.minute < 45:
        hour = now.hour - 1 if now.hour > 0 else 23
    else:
        hour = now.hour
    return f"{hour:02}30"

def forecast():
    params = {
        'serviceKey': SERVICE_KEY,
        'pageNo': '1',
        'numOfRows': '1000',
        'dataType': 'XML',
        'base_date': get_current_date_string(),
        'base_time': get_current_hour_string(),
        'nx': '55',
        'ny': '127'
    }

    res = requests.get(BASE_URL, params=params)
    dict_data = xmltodict.parse(res.text)

    weather_data = {}
    for item in dict_data['response']['body']['items']['item']:
        cat = item['category']
        val = item['fcstValue']
        if cat == 'T1H':
            weather_data['tmp'] = val
        elif cat == 'REH':
            weather_data['hum'] = val
        elif cat == 'SKY':
            weather_data['sky'] = val
        elif cat == 'PTY':
            weather_data['sky2'] = val

    return weather_data

def format_weather(data):
    result = "서울 날씨 : "
    sky = data.get('sky')
    sky2 = data.get('sky2')

    if sky2 == '0':
        result += { '1': '맑음', '3': '구름많음', '4': '흐림' }.get(sky, '알 수 없음')
    else:
        result += {
            '1': '비', '2': '비/눈', '3': '눈', '5': '빗방울',
            '6': '빗방울과 눈', '7': '눈날림'
        }.get(sky2, '알 수 없음')
    
    result += f"\n온도: {data.get('tmp', '?')}ºC\n습도: {data.get('hum', '?')}%"
    return result

@app.route('/')
def index():
    return render_template("index.html", weather=None)

@app.route('/weather', methods=['POST'])
def weather():
    try:
        weather_data = forecast()
        result = format_weather(weather_data)
    except Exception as e:
        result = f"에러 발생: {e}"
    return render_template("index.html", weather=result)

@app.route('/lcd', methods=['POST'])
def light_lcd():
    lcd.write_string('Raspberry Pi')
    
    #스레드로 분리해서 3초 후에 lcd 소등
    def delayed_clear():
        time.sleep(3)
        lcd.clear()

    threading.Thread(target=delayed_clear).start()

    return render_template("index.html", weather="lcd 작동!")

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=1234, debug=True)