import cv2
import mediapipe as mp
import torch
import numpy as np
from collections import deque
from model_cnn import EngagementCNN  # ✅ CNN 모델 정의 파일 (같은 디렉토리 있어야 함)

# === 설정 ===
SEQ_LEN = 30
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

# === 모델 로딩 ===
model = EngagementCNN()
model.load_state_dict(torch.load("checkpoint_best_cnn_model.pt", map_location=device))  # ✅ CNN 모델 체크포인트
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

# === 감정 이름 ===
emotion_names = ['Boredom', 'Engagement', 'Confusion', 'Frustration']

# === 시퀀스 버퍼 ===
sequence_buffer = deque(maxlen=SEQ_LEN)
frame_count = 0

# === 웹캠 시작 ===
cap = cv2.VideoCapture(0)

while cap.isOpened():
    ret, frame = cap.read()
    if not ret:
        break

    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = face_mesh.process(rgb)

    if results.multi_face_landmarks:
        for landmarks in results.multi_face_landmarks:
            # ✅ FaceMesh 벡터화 (468 * 3 = 1434차원)
            mesh = [coord for pt in landmarks.landmark for coord in (pt.x, pt.y, pt.z)]
            sequence_buffer.append(mesh)

            # 시각화
            mp_drawing.draw_landmarks(
                image=frame,
                landmark_list=landmarks,
                connections=mp_face_mesh.FACEMESH_TESSELATION,
                landmark_drawing_spec=None,
                connection_drawing_spec=drawing_spec
            )

            if len(sequence_buffer) == SEQ_LEN:
                input_tensor = torch.tensor(np.array(sequence_buffer), dtype=torch.float32)
                input_tensor = input_tensor.unsqueeze(0).to(device)  # (1, 30, 1434)

                with torch.no_grad():
                    preds = model(input_tensor).squeeze(0).cpu().numpy()  # (4,)

                # 화면에 출력
                y_offset = 30
                for i, emotion in enumerate(emotion_names):
                    text = f"{emotion}: {preds[i]:.2f}"
                    cv2.putText(frame, text, (10, y_offset),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 255), 2)
                    y_offset += 30

    cv2.imshow("Real-time Emotion Regression (CNN)", frame)
    frame_count += 1

    if cv2.waitKey(1) & 0xFF == 27:
        break

cap.release()
cv2.destroyAllWindows()
