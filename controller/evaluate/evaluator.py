import time
from collections import deque
from typing import Dict, List, Optional

# 프레임 별 판단이 아닌 좀 더 장기적인 판단을 위한 클래스
# 아직 개발중
class Evaluator:
    # 생성자
    # 메인 루프의 sleep(0.01)은 스케줄링 문제로 0.01초만을 슬립하는 것을 보장하지는 않는다.
    # 하지만 근사치로써는 충분하다 판단되어 루프 횟수로 5초 측정
    def __init__(self, window_sec: float = 5.0):
        self.window_size = int(window_sec * 100)  # 5초 기준 슬라이딩 윈도우
        self.feature_window: deque[Dict[str, float]] = deque(maxlen=self.window_size)

        # 상태 누적용
        self.eye_closure_count = 0
        self.yawn_count = 0
        self.last_update_time = time.time()

        # 중간 상태 확인 변수
        # 기존 프레임 정보를 바탕으로 구분
        self.eye_closing = False
        self.eye_size_decreasing = False
        self.yawning = False
        self.mouth_opening = False

        # 판단 결과
        self.current_state: Optional[str] = None
