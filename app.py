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

SERVICE_KEY = 'AMm%2FxXmDZB4pt2LVuBL54N8VXjDrP0za8yiM2z8Vu7yQVH03SPtufb1zPNSgL6%2FSQNdVyIC2GR%2FvbuLVRx%2ByxQ%3D%3D'

def lcd_temp_display(text1, text2):
    lcd.clear()
    lcd.write_string(text1)
    lcd.crlf()
    lcd.write_string(text2)
    threading.Thread(target=lambda: (time.sleep(3), lcd.clear())).start()

# 1. 대기오염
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

# 3. 날씨 (기존 유지)
# ...

# 4. 코로나19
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
        xml = requests.get(url, params=params).text
        item = xmltodict.parse(xml)['response']['body']['items']['item']
        confirmed = item['decideCnt']
        result = f"확진자수: {confirmed}명"
        lcd_temp_display("COVID19", f"확진자:{confirmed}")
    except Exception as e:
        result = f"에러: {e}"
    return render_template("index.html", weather=result)

# 5. 환율
@app.route('/exchange', methods=['POST'])
def exchange():
    try:
        # 실제 환율 API URL로 교체할 것
        url = "https://oapi.koreaexim.go.kr/site/program/financial/exchangeJSON?authkey=UpoQ3Ikqc3Cl7Crj7GnJINVRPRL8p2OU&searchdate=20250717&data=AP01"  # ← 예시 URL
        res = requests.get(url)
        data = res.json()

        # USD 환율만 추출
        usd = next((item for item in data if item['cur_unit'] == 'USD'), None)

        if not usd:
            raise ValueError("USD 환율 정보가 없습니다")

        # 쉼표 제거하고 실수형으로 변환
        usd_rate = float(usd['deal_bas_r'].replace(",", ""))
        result = f"💵 USD → KRW 환율\n기준환율: {usd_rate:.2f}₩"

        # LCD 출력
        lcd_temp_display("USD/KRW", f"{usd_rate:.2f}₩")

    except Exception as e:
        result = f"에러: {e}"

    return render_template("index.html", weather=result)


# 기본 페이지
@app.route('/')
def index():
    return render_template("index.html", weather=None)


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=1234, debug=True)
