from collections import deque

# 프레임 별 판단이 아닌 좀 더 장기적인 판단을 위한 클래스
class Evaluator:
    # 생성자
    def __init__(self, window_sec: float = 5.0):
        self.window_size = int(window_sec * 30)  # 30프레임 기준, 5초 기준 슬라이딩 윈도우
        self.eye_window = deque(maxlen=self.window_size)
        self.mouth_window = deque(maxlen=self.window_size)
        self.engagement_window = deque(maxlen=self.window_size)

        # 상태 누적용
        self.eye_closure_count = 0
        self.yawn_count = 0
        self.engagement_sum = 0

    def update(self, engagement_score, features):
        eye = (features["Left Eye Open"] + features["Right Eye Open"]) / 2.0
        mouth = features["Mouth Closed"]

        if len(self.engagement_window) == self.window_size:
            if self.eye_window[0] < 3.0:
                self.eye_closure_count -= 1
            if self.mouth_window[0] < 3.0:
                self.yawn_count -= 1
            self.engagement_sum -= self.engagement_window[0]

        if eye < 3.0:
            self.eye_closure_count += 1
        if mouth < 3.0:
            self.yawn_count += 1
        self.engagement_sum += engagement_score

        self.eye_window.append(eye)
        self.mouth_window.append(mouth)
        self.engagement_window.append(engagement_score)

    def get_status(self):
        return {"eye_closed": self.eye_closure_count, "yawn": self.yawn_count, "engagement_average": self.engagement_sum / float(len(self.engagement_window))}