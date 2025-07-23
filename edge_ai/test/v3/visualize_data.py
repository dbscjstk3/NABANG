import os
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
from mpl_toolkits.mplot3d import Axes3D
from glob import glob

# 📂 분석할 경로
base_dir = r"C:/Users/SSAFY/Desktop/edge_ai/v3/processed_train_csv"
csv_files = sorted([f for f in glob(os.path.join(base_dir, "*.csv")) if "_label" not in f])

for csv_path in csv_files:
    try:
        # 라벨 경로 매칭
        filename = os.path.basename(csv_path)
        name_wo_ext = os.path.splitext(filename)[0]
        label_path = os.path.join(base_dir, f"{name_wo_ext}_label.csv")

        if not os.path.exists(label_path):
            print(f"[❌] 라벨 없음: {label_path}")
            continue

        # CSV 로드
        df = pd.read_csv(csv_path)
        labels = pd.read_csv(label_path).values.squeeze()

        # 포인트 #1의 좌표
        x = df.iloc[:, 0]
        y = df.iloc[:, 1]
        z = df.iloc[:, 2]

        frame_count = len(df)

        # 3D 플롯
        fig = plt.figure(figsize=(10, 7))
        ax = fig.add_subplot(111, projection='3d')

        sc = ax.scatter(x, y, z, c=np.arange(frame_count), cmap='viridis', s=20)
        plt.colorbar(sc, label="Frame Index")

        ax.set_xlabel("X")
        ax.set_ylabel("Y")
        ax.set_zlabel("Z")
        ax.set_title(f"FaceMesh Point #1 - {name_wo_ext}")

        # ⬅️ 그래프에 라벨 표시
        label_text = f"Labels: {np.array2string(labels, separator=', ')}"
        ax.text2D(0.05, 0.95, label_text, transform=ax.transAxes, fontsize=10, bbox=dict(boxstyle="round", fc="white", ec="gray"))

        # 저장
        save_path = os.path.join(base_dir, f"face_point1_plot_{name_wo_ext}.png")
        plt.savefig(save_path)
        plt.close()
        print(f"[✅] 저장 완료: {save_path}")

    except Exception as e:
        print(f"[⚠️] 에러 - {csv_path}: {e}")
