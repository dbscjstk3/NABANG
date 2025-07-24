import os
import cv2
import numpy as np
import pandas as pd
import torch
import torch.nn as nn
from torch.utils.data import Dataset, DataLoader
from glob import glob
from tqdm import tqdm
import mediapipe as mp
import random

# ---------- Dataset ----------

class FaceMeshFromImageDataset(Dataset):
    def __init__(self, image_label_pairs):
        self.pairs = image_label_pairs
        self.face_mesh = mp.solutions.face_mesh.FaceMesh(
            static_image_mode=True,
            refine_landmarks=True,
            max_num_faces=1,
            min_detection_confidence=0.3
        )

    def __len__(self):
        return len(self.pairs)

    def __getitem__(self, idx):
        img_path, csv_path = self.pairs[idx]

        # --- 이미지 로드 및 face mesh 추출 ---
        image = cv2.imread(img_path)
        image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        results = self.face_mesh.process(image_rgb)

        if not results.multi_face_landmarks:
            raise ValueError(f"[ERROR] No face mesh found in image: {img_path}")

        face_landmarks = results.multi_face_landmarks[0]
        keypoints = []
        for lm in face_landmarks.landmark:
            keypoints.extend([lm.x, lm.y, lm.z])
        x = np.array(keypoints, dtype=np.float32)  # shape: (1434,)

        # --- 라벨 로드 및 정규화 ---
        df = pd.read_csv(csv_path)
        label = df.iloc[0, :3].to_numpy(dtype=np.float32)

        label[0] /= 10.0       # boredom: 0~10 → 0~1
        label[1] /= 20.0       # engagement: 0~20 → 0~1
        label[2] /= 20.0       # eye_closed: 0~20 → 0~1

        return torch.tensor(x, dtype=torch.float32), torch.tensor(label, dtype=torch.float32)

# ---------- CNN Model ----------

class EngagementCNN(nn.Module):
    def __init__(self, input_dim=1434, num_classes=3, dropout=0.3):
        super().__init__()
        self.conv_layers = nn.Sequential(
            nn.Conv1d(input_dim, 256, kernel_size=3, padding=1),
            nn.ReLU(),
            nn.BatchNorm1d(256),
            nn.Conv1d(256, 200, kernel_size=3, padding=1),
            nn.ReLU(),
            nn.BatchNorm1d(200),
            nn.Conv1d(200, 128, kernel_size=3, padding=1),
            nn.ReLU(),            
            nn.BatchNorm1d(128),
            nn.Conv1d(128, 128, kernel_size=3, padding=1),
            nn.ReLU(),
            nn.BatchNorm1d(128),
            nn.Conv1d(128, 64, kernel_size=3, padding=1),
            nn.ReLU(),
            nn.BatchNorm1d(64)
        )
        self.global_pool = nn.AdaptiveAvgPool1d(1)
        self.head = nn.Sequential(
            nn.Flatten(),
            nn.LayerNorm(64),
            nn.ReLU(),
            nn.Dropout(dropout),
            nn.Linear(64, num_classes),
            nn.Sigmoid()
        )

    def forward(self, x):  # x: (B, F)
        x = x.unsqueeze(-1)             # (B, F, 1)
        x = self.conv_layers(x)         # (B, 64, 1)
        x = self.global_pool(x)         # (B, 64, 1)
        return self.head(x)             # (B, 3)

# ---------- Train Function ----------

def train_model(train_loader, val_loader, model, device, epochs=10, save_dir='.', prefix='cnn_model_v2'):
    criterion = nn.MSELoss()
    optimizer = torch.optim.AdamW(model.parameters(), lr=1e-3, weight_decay=1e-2)
    scheduler = torch.optim.lr_scheduler.ReduceLROnPlateau(optimizer, mode='min', factor=0.5, patience=3)
    best_val_loss = float('inf')

    for epoch in range(epochs):
        model.train()
        train_loss = 0
        for x, y in tqdm(train_loader, desc=f"[Train Epoch {epoch+1}]"):
            x, y = x.to(device), y.to(device)
            optimizer.zero_grad()
            out = model(x)
            loss = criterion(out, y)
            loss.backward()
            optimizer.step()
            train_loss += loss.item()

        model.eval()
        val_loss = 0
        with torch.no_grad():
            for x, y in val_loader:
                x, y = x.to(device), y.to(device)
                out = model(x)
                loss = criterion(out, y)
                val_loss += loss.item()

        avg_train = train_loss / len(train_loader)
        avg_val = val_loss / len(val_loader)
        scheduler.step(avg_val)
        print(f"Epoch {epoch+1}: Train Loss={avg_train:.4f}, Val Loss={avg_val:.4f}")

        if avg_val < best_val_loss:
            best_val_loss = avg_val
            save_path = os.path.join(save_dir, f"checkpoint_best_model_epoch{epoch+1}_{prefix}.pt")
            torch.save(model.state_dict(), save_path)
            print(f"✅ Best model saved: {save_path} (val loss improved)")

    # 마지막 모델 저장
    last_path = os.path.join(save_dir, f"checkpoint_last_{prefix}.pt")
    torch.save(model.state_dict(), last_path)
    print(f"📦 Last model saved after all epochs: {last_path}")

# ---------- Main ----------

def main():
    data_dir = 'extracted_image_cnn/did'
    batch_size = 16
    epochs = 20
    save_dir = '.'  # 저장 경로
    model_prefix = 'cnn_model_v2'
    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')

    # --- 파일 매칭 ---
    image_paths = sorted([p for p in glob(os.path.join(data_dir, "*.png"))])
    label_paths = [p.replace(".png", "_label.csv") for p in image_paths]
    image_label_pairs = [(img, lbl) for img, lbl in zip(image_paths, label_paths) if os.path.exists(lbl)]

    # 셔플 & 7:3 split
    random.shuffle(image_label_pairs)
    split_idx = int(0.7 * len(image_label_pairs))
    train_pairs = image_label_pairs[:split_idx]
    val_pairs = image_label_pairs[split_idx:]

    print(f"✅ 총 {len(image_label_pairs)} 샘플 중 {len(train_pairs)} 학습 / {len(val_pairs)} 검증")

    train_dataset = FaceMeshFromImageDataset(train_pairs)
    val_dataset = FaceMeshFromImageDataset(val_pairs)

    train_loader = DataLoader(train_dataset, batch_size=batch_size, shuffle=True)
    val_loader = DataLoader(val_dataset, batch_size=batch_size, shuffle=False)

    model = EngagementCNN().to(device)
    train_model(train_loader, val_loader, model, device, epochs=epochs, save_dir=save_dir, prefix=model_prefix)

if __name__ == '__main__':
    main()
