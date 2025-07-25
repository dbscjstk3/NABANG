import cv2
import mediapipe as mp
import numpy as np

# ========== 얼굴 기준 정규화 함수 ==========
def normalize_landmarks_to_face(landmarks):
    xs = [pt[0] for pt in landmarks]
    ys = [pt[1] for pt in landmarks]
    zs = [pt[2] for pt in landmarks]

    min_x, max_x = min(xs), max(xs)
    min_y, max_y = min(ys), max(ys)
    min_z, max_z = min(zs), max(zs)

    width = max_x - min_x + 1e-6
    height = max_y - min_y + 1e-6
    depth = max_z - min_z + 1e-6

    return [
        (
            (pt[0] - min_x) / width,
            (pt[1] - min_y) / height,
            (pt[2] - min_z) / depth
        ) for pt in landmarks
    ]

# ========== MediaPipe 초기화 ==========
mp_face_mesh = mp.solutions.face_mesh
face_mesh = mp_face_mesh.FaceMesh(
    static_image_mode=False,
    max_num_faces=1,
    refine_landmarks=True,  # refine=True → iris 추출 가능
    min_detection_confidence=0.5,
    min_tracking_confidence=0.5
)
mp_drawing = mp.solutions.drawing_utils

# ========== 웹캠 실행 ==========
cap = cv2.VideoCapture(0)

while cap.isOpened():
    ret, frame = cap.read()
    if not ret:
        break

    image_shape = frame.shape[:2]
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = face_mesh.process(rgb)

    if results.multi_face_landmarks:
        for face_landmarks in results.multi_face_landmarks:
            # === 랜드마크 정규화 ===
            raw_landmarks = [(pt.x, pt.y, pt.z) for pt in face_landmarks.landmark]
            face_relative_landmarks = normalize_landmarks_to_face(raw_landmarks)

            # === 동공 좌표 (얼굴 기준 상대 좌표) ===
            iris_left = face_relative_landmarks[468]
            iris_right = face_relative_landmarks[473]

            # === 출력 ===
            iris_text_l = f"Left Iris (norm): x={iris_left[0]:.3f}, y={iris_left[1]:.3f}, z={iris_left[2]:.3f}"
            iris_text_r = f"Right Iris (norm): x={iris_right[0]:.3f}, y={iris_right[1]:.3f}, z={iris_right[2]:.3f}"
            print(iris_text_l)
            print(iris_text_r)

            # === 화면 시각화 ===
            mp_drawing.draw_landmarks(
                image=frame,
                landmark_list=face_landmarks,
                connections=mp_face_mesh.FACEMESH_TESSELATION,
                landmark_drawing_spec=None,
                connection_drawing_spec=mp_drawing.DrawingSpec(color=(0, 255, 0), thickness=1)
            )

            # 텍스트 화면 출력
            cv2.putText(frame, iris_text_l, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 0), 1)
            cv2.putText(frame, iris_text_r, (10, 55), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 0), 1)

    cv2.imshow("FaceMesh with Iris Coordinates", frame)
    if cv2.waitKey(1) & 0xFF == 27:
        break

cap.release()
cv2.destroyAllWindows()
