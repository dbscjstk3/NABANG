from flask import Flask, render_template, request
import requests
from datetime import datetime
import xmltodict
import time
import threading
from RPLCD.i2c import CharLCD

app = Flask(__name__)

# LCD 설정
I2C_ADDR = 0x27
lcd = CharLCD('PCF8574', I2C_ADDR, port=1)

# 공공데이터 서비스 키
SERVICE_KEY = 'AMm%2FxXmDZB4pt2LVuBL54N8VXjDrP0za8yiM2z8Vu7yQVH03SPtufb1zPNSgL6%2FSQNdVyIC2GR%2FvbuLVRx%2ByxQ%3D%3D'

# LCD 자동 초기화 출력 함수
def lcd_temp_display(line1, line2):
    lcd.clear()
    lcd.write_string(line1[:16])
    lcd.crlf()
    lcd.write_string(line2[:16])
    threading.Thread(target=lambda: (time.sleep(3), lcd.clear())).start()

# 메인 페이지
@app.route('/')
def index():
    return render_template("index.html", weather=None)

# 날씨 API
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
    BASE_URL = 'http://apis.data.go.kr/1360000/VilageFcstInfoService_2.0/getUltraSrtFcst'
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

@app.route('/weather', methods=['POST'])
def weather():
    try:
        weather_data = forecast()
        result = format_weather(weather_data)
        lcd_temp_display("날씨", f"{weather_data['tmp']}도 {weather_data['hum']}%")
    except Exception as e:
        result = f"에러 발생: {e}"
    return render_template("index.html", weather=result)

@app.route('/lcd', methods=['POST'])
def light_lcd():
    lcd.write_string('Raspberry Pi')
    threading.Thread(target=lambda: (time.sleep(3), lcd.clear())).start()
    return render_template("index.html", weather="lcd 작동!")

# 대기오염
@app.route('/air', methods=['POST'])
def air():
    try:
        url = "http://apis.data.go.kr/B552584/ArpltnInforInqireSvc/getMsrstnAcctoRltmMesureDnsty"
        params = {
            'serviceKey': SERVICE_KEY,
            'returnType': 'json',
            'numOfRows': '1',
            'pageNo': '1',
            'stationName': '종로구',
            'dataTerm': 'DAILY',
            'ver': '1.3'
        }
        res = requests.get(url, params=params).json()
        item = res['response']['body']['items'][0]
        pm10 = item['pm10Value']
        pm25 = item['pm25Value']
        result = f"PM10: {pm10}, PM2.5: {pm25}"
        lcd_temp_display(f"PM10:{pm10}", f"PM2.5:{pm25}")
    except Exception as e:
        result = f"에러: {e}"
    return render_template("index.html", weather=result)

# 2. 교통 (카카오API 필요, 단순 예시로 구현)
@app.route('/traffic', methods=['POST'])
def traffic():
    # 여긴 실제 Kakao REST API key, origin, dest 값 필요
    try:
        kakao_key = "b84d8880ffcd52acd06a4a3677e3a431"
        headers = {"Authorization": f"KakaoAK {kakao_key}"}
        params = {'origin': '127.1058342,37.359708', 'destination': '127.108621,37.401219', 'priority': 'RECOMMEND'}
        res = requests.get("https://apis-navi.kakaomobility.com/v1/directions", params=params, headers=headers)
        data = res.json()
        time_min = int(data['routes'][0]['summary']['duration'] / 60)
        result = f"예상시간: {time_min}분"
        lcd_temp_display("Traffic Time", f"{time_min} min")
    except Exception as e:
        result = f"에러: {e}"
    return render_template("index.html", weather=result)


# 코로나
@app.route('/covid', methods=['POST'])
def covid():
    try:
        url = "http://openapi.data.go.kr/openapi/service/rest/Covid19/getCovid19InfStateJson"
        params = {
            'serviceKey': SERVICE_KEY,
            'pageNo': '1',
            'numOfRows': '1',
            'startCreateDt': datetime.now().strftime("%Y%m%d"),
            'endCreateDt': datetime.now().strftime("%Y%m%d")
        }
        res = requests.get(url, params=params).text
        item = xmltodict.parse(res)['response']['body']['items']['item']
        confirmed = item['decideCnt']
        result = f"코로나 확진자: {confirmed}명"
        lcd_temp_display("코로나 확진자", f"{confirmed}명")
    except Exception as e:
        result = f"에러: {e}"
    return render_template("index.html", weather=result)

# USD 환율만 출력
@app.route('/exchange', methods=['POST'])
def exchange():
    try:
        # 실제 API URL로 교체 필요
        url = "https://oapi.koreaexim.go.kr/site/program/financial/exchangeJSON?authkey=UpoQ3Ikqc3Cl7Crj7GnJINVRPRL8p2OU&searchdate=20250717&data=AP01"  # 여기에 실제 API 입력
        res = requests.get(url)
        data = res.json()

        usd = next((item for item in data if item['cur_unit'] == 'USD'), None)

        if not usd:
            raise ValueError("USD 환율 정보 없음")

        usd_rate = float(usd['deal_bas_r'].replace(",", ""))
        result = f"💱 USD → KRW 환율\n기준환율: {usd_rate:.2f}₩"
        lcd_temp_display("USD/KRW", f"{usd_rate:.2f}₩")
    except Exception as e:
        result = f"에러: {e}"
    return render_template("index.html", weather=result)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=1234, debug=True)
