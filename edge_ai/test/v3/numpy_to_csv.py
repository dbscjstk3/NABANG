import os
import numpy as np
import pandas as pd

# 변환할 npy 파일이 있는 디렉터리 경로 지정
input_dir = "processed_train"  # 또는 val, test 등 원하는 폴더로 변경
output_dir = "processed_train_csv"

os.makedirs(output_dir, exist_ok=True)

# npy 파일 순회
for filename in os.listdir(input_dir):
    if filename.endswith(".npy"):
        npy_path = os.path.join(input_dir, filename)
        csv_path = os.path.join(output_dir, filename.replace(".npy", ".csv"))

        # npy 파일 로드
        data = np.load(npy_path)  # shape: (T, 1434)
        
        # DataFrame으로 변환
        df = pd.DataFrame(data)
        
        # CSV 저장
        df.to_csv(csv_path, index=False)

        print(f"✅ Saved: {csv_path}")

input_dir = "processed_validation"  # 또는 val, test 등 원하는 폴더로 변경
output_dir = "processed_validation_csv"

# npy 파일 순회
for filename in os.listdir(input_dir):
    if filename.endswith(".npy"):
        npy_path = os.path.join(input_dir, filename)
        csv_path = os.path.join(output_dir, filename.replace(".npy", ".csv"))

        # npy 파일 로드
        data = np.load(npy_path)  # shape: (T, 1434)
        
        # DataFrame으로 변환
        df = pd.DataFrame(data)
        
        # CSV 저장
        df.to_csv(csv_path, index=False)

        print(f"✅ Saved: {csv_path}")