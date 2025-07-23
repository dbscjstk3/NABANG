import cv2
import mediapipe as mp
import numpy as np
import os
import pandas as pd
from tqdm import tqdm

# Face Mesh로 랜드마크를 시퀀스로 추출
# 🔧 설정
VIDEO_DIR = '../assets/DaiSEE/DataSet/Validation'
LABEL_CSV = '../assets/DaiSEE/Labels/AllLabels.csv'
OUTPUT_DIR = 'processed_validation'
EXPECTED_LENGTH = 150                   # 고정 시퀀스 길이 (프레임 수)

# MediaPipe Face Mesh 초기화
mp_face_mesh = mp.solutions.face_mesh
face_mesh = mp_face_mesh.FaceMesh(
    static_image_mode=False,
    max_num_faces=1,
    refine_landmarks=True,
    min_detection_confidence=0.5,
    min_tracking_confidence=0.5
)

# 📄 CSV 라벨 로딩
label_df = pd.read_csv(LABEL_CSV)

# 컬럼명 strip
label_df.columns = label_df.columns.str.strip()
label_dict = {
    row['ClipID']: [row['Boredom'], row['Engagement'], row['Confusion'], row['Frustration']]
    for _, row in label_df.iterrows()
}

# 📁 출력 폴더 생성
os.makedirs(OUTPUT_DIR, exist_ok=True)

def uniform_sample_sequence(sequence, target_len):
    total = len(sequence)
    if total == target_len:
        return sequence
    elif total < target_len:
        padding = [np.zeros_like(sequence[0])] * (target_len - total)
        return sequence + padding
    else:
        indices = np.linspace(0, total - 1, target_len).astype(int)
        return [sequence[i] for i in indices]

# 영상에서 face mesh 시퀀스 추출
def extract_face_landmarks_from_video(video_path, expected_length=EXPECTED_LENGTH):
    cap = cv2.VideoCapture(video_path)
    mesh_sequence = []

    while True:
        ret, frame = cap.read()
        if not ret:
            break
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        result = face_mesh.process(frame_rgb)

        if result.multi_face_landmarks:
            face = result.multi_face_landmarks[0]
            landmarks = [coord for pt in face.landmark for coord in (pt.x, pt.y, pt.z)]
            mesh_sequence.append(landmarks)
        else:
            mesh_sequence.append([0.0] * (478 * 3))

    cap.release()

    # Uniform Sampling 적용
    mesh_sequence = uniform_sample_sequence(mesh_sequence, expected_length)
    return np.array(mesh_sequence)  # shape: (T, 1434)

# 전체 처리 루프
for subject_folder in tqdm(os.listdir(VIDEO_DIR), desc="Subjects"):
    subject_path = os.path.join(VIDEO_DIR, subject_folder)
    if not os.path.isdir(subject_path):
        continue

    for video_folder in os.listdir(subject_path):
        video_path = os.path.join(subject_path, video_folder)
        if not os.path.isdir(video_path):
            continue

        for file in os.listdir(video_path):
            if not file.endswith('.avi'):
                continue

            full_path = os.path.join(video_path, file)
            base_name = file

            # ✅ 이미 처리된 경우 skip
            if os.path.exists(f"{OUTPUT_DIR}/{base_name}.npy") and os.path.exists(f"{OUTPUT_DIR}/{base_name}_label.npy"):
                print(f"[✔] 이미 처리됨: {base_name} → 건너뜀")
                continue
            
            if base_name not in label_dict:
                print(f"[!] 라벨 없음: {base_name} → 스킵")
                continue

            # FaceMesh 추출
            sequence = extract_face_landmarks_from_video(full_path)

            # 저장
            np.save(os.path.join(OUTPUT_DIR, f"{base_name}.npy"), sequence)
            label = np.array(label_dict[base_name])
            np.save(os.path.join(OUTPUT_DIR, f"{base_name}_label.npy"), label)
