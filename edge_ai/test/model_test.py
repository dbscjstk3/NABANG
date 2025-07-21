import cv2
import mediapipe as mp
import torch
import numpy as np
from model import LSTMAttentionRegressor  # 너가 만든 모델 클래스 import

# === 모델 설정 ===
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
model = LSTMAttentionRegressor()
model.load_state_dict(torch.load("assets/result/best_model.pth", map_location=device))
model.eval().to(device)

# === MediaPipe 초기화 ===
mp_face_mesh = mp.solutions.face_mesh
face_mesh = mp_face_mesh.FaceMesh(
    static_image_mode=False,
    max_num_faces=1,
    refine_landmarks=True,
    min_detection_confidence=0.5,
    min_tracking_confidence=0.5
)

mp_drawing = mp.solutions.drawing_utils
drawing_spec = mp_drawing.DrawingSpec(thickness=1, circle_radius=1)

# === 웹캠 설정 ===
cap = cv2.VideoCapture(0)

frame_count = 0
predicted_score = None

while cap.isOpened():
    ret, frame = cap.read()
    if not ret:
        break

    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = face_mesh.process(rgb)

    if results.multi_face_landmarks:
        for landmarks in results.multi_face_landmarks:
            # 랜드마크 468개 x,y,z 추출 → 1 x 1404 벡터
            input_vector = []
            for lm in landmarks.landmark:
                input_vector.extend([lm.x, lm.y, lm.z])
            input_tensor = torch.tensor(input_vector, dtype=torch.float32).reshape(1, 1, -1).to(device)

            # 매 5프레임마다 추론 (과도한 연산 방지)
            if frame_count % 5 == 0:
                with torch.no_grad():
                    predicted_score = model(input_tensor).item()  # 0~1 사이

            # 얼굴 표시
            mp_drawing.draw_landmarks(
                image=frame,
                landmark_list=landmarks,
                connections=mp_face_mesh.FACEMESH_TESSELATION,
                landmark_drawing_spec=None,
                connection_drawing_spec=drawing_spec
            )

    # 집중도 출력
    if predicted_score is not None:
        text = f"Attention: {predicted_score:.2f}"
        cv2.putText(frame, text, (10, frame.shape[0] - 10),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)

    cv2.imshow('Face Mesh Attention Predictor', frame)
    frame_count += 1

    if cv2.waitKey(1) & 0xFF == 27:  # ESC 키
        break

cap.release()
cv2.destroyAllWindows()
