import cv2
import mediapipe as mp

# MediaPipe Face Mesh 초기화 (정적 이미지 모드)
mp_face_mesh = mp.solutions.face_mesh
face_mesh = mp_face_mesh.FaceMesh(
    static_image_mode=True,
    max_num_faces=1,
    refine_landmarks=True,  # 눈, 입술 등에 더 정밀하게
    min_detection_confidence=0.5)

# 시각화 도구
mp_drawing = mp.solutions.drawing_utils
drawing_spec = mp_drawing.DrawingSpec(thickness=1, circle_radius=1)

# 이미지 불러오기
image_path = 'sleep_image/sleep_10.png'  # 여기에 이미지 파일 경로 입력
image = cv2.imread(image_path)

# RGB 변환
rgb_image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)

# 얼굴 메쉬 분석
results = face_mesh.process(rgb_image)

# 결과가 있으면 그리기
if results.multi_face_landmarks:
    for face_landmarks in results.multi_face_landmarks:
        mp_drawing.draw_landmarks(
            image=image,
            landmark_list=face_landmarks,
            connections=mp_face_mesh.FACEMESH_TESSELATION,
            landmark_drawing_spec=None,
            connection_drawing_spec=drawing_spec)

        # 좌표 출력
        h, w, _ = image.shape
        print("=== Face Mesh Landmarks ===")
        for idx, lm in enumerate(face_landmarks.landmark):
            x, y, z = lm.x * w, lm.y * h, lm.z
            print(f"Point {idx}: x={x:.2f}, y={y:.2f}, z={z:.4f}")

# 이미지 시각화
cv2.imshow("Face Mesh Result", image)
cv2.waitKey(0)
cv2.destroyAllWindows()
