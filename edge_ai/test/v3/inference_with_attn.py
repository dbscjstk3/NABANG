import cv2
import mediapipe as mp
import torch
import numpy as np
from model_cnn_attn import EngagementCNNWithAttention as EngagementCNN  # ✅ 클래스명 일치시키고, 기존 코드 유지


# === 설정 ===
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

# === 모델 로드 ===
model = EngagementCNN()
model.load_state_dict(torch.load("checkpoint_last_cnn_attn_model.pt", map_location=device))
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

# === 예측 항목 ===
labels = ['Boredom (0~10)', 'Engagement (0~20)', 'Eye Closed (0~20)']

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
            mesh = [coord for pt in landmarks.landmark for coord in (pt.x, pt.y, pt.z)]
            x = torch.tensor(mesh, dtype=torch.float32).unsqueeze(0).to(device)  # (1, 1434)

            with torch.no_grad():
                pred = model(x).squeeze(0).cpu().numpy()  # (3,)

            # 정규화 해제
            pred_denorm = np.array([
                pred[0] * 10.0,     # boredom
                pred[1] * 20.0,     # engagement
                pred[2] * 20.0      # eye_closed
            ])

            # 시각화
            mp_drawing.draw_landmarks(
                image=frame,
                landmark_list=landmarks,
                connections=mp_face_mesh.FACEMESH_TESSELATION,
                landmark_drawing_spec=None,
                connection_drawing_spec=drawing_spec
            )

            # 텍스트 출력
            for i, label in enumerate(labels):
                text = f"{label}: {pred_denorm[i]:.1f}"
                cv2.putText(frame, text, (10, 30 + i*30),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 255), 2)

    cv2.imshow("Real-time FaceMesh Regression (CNN + Attention)", frame)

    if cv2.waitKey(1) & 0xFF == 27:
        break

cap.release()
cv2.destroyAllWindows()
