import os
import cv2
import pandas as pd
import mediapipe as mp
from tqdm import tqdm

# MediaPipe 초기화
mp_face_mesh = mp.solutions.face_mesh
face_mesh = mp_face_mesh.FaceMesh(
    static_image_mode=False,
    max_num_faces=1,
    refine_landmarks=True,
    min_detection_confidence=0.5,
    min_tracking_confidence=0.5
)

# 라벨 파일 로딩
label_csv = pd.read_csv("assets/DAiSEE/Labels/TrainLabels.csv")  # 또는 TestLabels.csv, ValidationLabels.csv
label_dict = label_csv.set_index("ClipID").T.to_dict()

# 전처리 저장 폴더
os.makedirs("assets/processed_v2", exist_ok=True)

# 데이터셋 경로 설정
root_dir = "assets/DAiSEE/DataSet/Train"  # 또는 Test, Validation

# 결과 저장
output_rows = []

# 모든 subject 폴더 탐색
for subject_id in tqdm(os.listdir(root_dir), desc="Subjects"):
    subject_path = os.path.join(root_dir, subject_id)
    if not os.path.isdir(subject_path):
        continue

    # 각 subject의 영상들
    for video_folder in os.listdir(subject_path):
        video_path = os.path.join(subject_path, video_folder)
        if not os.path.isdir(video_path):
            continue

        # .avi 파일 찾기
        video_files = [f for f in os.listdir(video_path) if f.endswith(".avi")]
        if not video_files:
            continue

        video_file = video_files[0]
        clip_id = video_file.replace(".avi", "")
        full_video_path = os.path.join(video_path, video_file)

        # 라벨 불러오기
        if clip_id not in label_dict:
            print(f"⚠️ Clip {clip_id} 라벨 없음. 건너뜀.")
            continue

        label_row = label_dict[clip_id]
        engagement = label_row["Engagement"]
        boredom = label_row["Boredom"]
        confusion = label_row["Confusion"]
        frustration = label_row["Frustration"]

        # 영상 처리
        cap = cv2.VideoCapture(full_video_path)
        while True:
            ret, frame = cap.read()
            if not ret:
                break

            # RGB 변환
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            result = face_mesh.process(rgb)

            if result.multi_face_landmarks:
                landmarks = result.multi_face_landmarks[0].landmark
                row = []
                for lm in landmarks:
                    row.extend([lm.x, lm.y, lm.z])
                row.extend([engagement, boredom, confusion, frustration])
                output_rows.append(row)

        cap.release()

# CSV 저장
cols = [f"{axis}_{i}" for i in range(478) for axis in ("x", "y", "z")]
cols += ["engagement", "boredom", "confusion", "frustration"]

df = pd.DataFrame(output_rows, columns=cols)
df.to_csv("assets/preprocessed/train_set.csv", index=False)
