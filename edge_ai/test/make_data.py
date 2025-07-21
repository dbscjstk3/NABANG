import os
import cv2
import csv
import mediapipe as mp
from tqdm import tqdm  # tqdm 추가

# 경로 설정
root_dir = 'assets/train_data'
output_csv = 'assets/preprocessed/landmarks_with_label.csv'

# MediaPipe Face Mesh 초기화
mp_face_mesh = mp.solutions.face_mesh
face_mesh = mp_face_mesh.FaceMesh(static_image_mode=False,
                                   max_num_faces=1,
                                   refine_landmarks=True,
                                   min_detection_confidence=0.5,
                                   min_tracking_confidence=0.5)

# CSV 저장
with open(output_csv, 'w', newline='') as csvfile:
    writer = csv.writer(csvfile)
    header = [f'{axis}{i}' for i in range(478) for axis in ['x', 'y', 'z']] + ['label']
    writer.writerow(header)

    for label_str in ['notdrowsy', 'drowsy']:
        label = 0 if label_str == 'notdrowsy' else 1
        folder_path = os.path.join(root_dir, label_str)
        file_list = [f for f in os.listdir(folder_path) if f.lower().endswith(('.jpg', '.jpeg', '.png'))]

        # tqdm 적용
        for filename in tqdm(file_list, desc=f"Processing {label_str}", unit="img"):
            img_path = os.path.join(folder_path, filename)
            image = cv2.imread(img_path)
            if image is None:
                print(f"❗ 이미지 로딩 실패: {img_path}")
                continue

            image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            results = face_mesh.process(image_rgb)

            if results.multi_face_landmarks:
                landmarks = results.multi_face_landmarks[0].landmark
                row = []
                for lm in landmarks:
                    row.extend([lm.x, lm.y, lm.z])
                row.append(label)
                writer.writerow(row)
            else:
                print(f"😐 얼굴 감지 실패: {img_path}")
