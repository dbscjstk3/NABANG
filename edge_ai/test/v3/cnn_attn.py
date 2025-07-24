import os
import cv2
import numpy as np
import pandas as pd
import torch
import torch.nn as nn
import torch.nn.functional as F
from torch.utils.data import Dataset, DataLoader
from glob import glob
from tqdm import tqdm
import mediapipe as mp
import random

def compute_eye_area_weights_with_face_scale(landmarks, image_shape):
    """
    얼굴 면적 대비 눈두덩이 기준 면적과 실제 눈 개방 면적을 비교해 가중치 계산
    반환: (engagement_weight, eye_closed_weight, eye_open_ratio)
    """
    h, w = image_shape[:2]

    # === 얼굴 외곽 (윤곽) ===
    face_outline_indices = [10, 338, 297, 332, 284, 251, 389, 356, 454, 323,
                            361, 288, 397, 365, 379, 378, 400, 377, 152, 148,
                            176, 149, 150, 136, 172, 58, 132, 93, 234, 127]

    # === 눈두덩이 (eye socket) ===
    left_eye_socket = [33, 133, 159, 158, 157, 173, 144, 145, 153, 154, 155, 133]
    right_eye_socket = [263, 362, 386, 385, 384, 398, 373, 374, 380, 381, 382, 362]

    # === 눈이 실제로 열린 부분 ===
    left_eye_open = [159, 160, 161, 246, 33, 7, 163, 144, 145, 153, 154]
    right_eye_open = [386, 387, 388, 466, 263, 249, 390, 373, 374, 380, 381]

    def compute_area(indices):
        pts = np.array([[landmarks[i].x * w, landmarks[i].y * h] for i in indices], dtype=np.int32)
        return cv2.contourArea(pts)

    # === 면적 계산 ===
    face_area = compute_area(face_outline_indices)
    socket_area = (compute_area(left_eye_socket) + compute_area(right_eye_socket)) / 2
    open_area = (compute_area(left_eye_open) + compute_area(right_eye_open)) / 2

    # === 정규화 ===
    # 눈두덩이 면적을 얼굴 기준으로 정규화
    socket_ratio = socket_area / (face_area + 1e-6)  # 사람마다 눈 크기 보정용 기준
    open_ratio = open_area / (socket_area + 1e-6)    # 현재 눈이 떠진 정도

    # === 가중치 계산 ===
    # open_ratio → 현재 눈 감김 상태
    # socket_ratio → 얼굴 내 눈의 절대 크기
    eye_open_ratio = open_ratio * socket_ratio * 5.0  # 스케일 조정
    eye_open_ratio = np.clip(eye_open_ratio, 0.0, 1.5)

    engagement_weight = min(1.5, max(0.6, eye_open_ratio * 1.5))
    eye_closed_weight = max(0.4, 2.0 - engagement_weight)

    return engagement_weight, eye_closed_weight, eye_open_ratio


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
        
        # face mesh landmarks 추출 후
        landmarks = results.multi_face_landmarks[0].landmark
        keypoints = []
        for lm in landmarks:
            keypoints.extend([lm.x, lm.y, lm.z])
        x = np.array(keypoints, dtype=np.float32)

        # === 보정 가중치 계산 ===
        eng_w, eye_w, eye_open_ratio = compute_eye_area_weights_with_face_scale(landmarks, image.shape)

        # === 라벨 적용 ===
        df = pd.read_csv(csv_path)
        label = df.iloc[0, :3].to_numpy(dtype=np.float32)
        label[1] *= eng_w     # engagement
        label[2] *= eye_w     # eye_closed

        # === 정규화 ===
        label[0] /= 10.0
        label[1] /= 20.0
        label[2] /= 20.0

        return torch.tensor(x, dtype=torch.float32), torch.tensor(label, dtype=torch.float32)

# ---------- Self-Attention ----------

class SelfAttention(nn.Module):
    def __init__(self, dim, heads=4):
        super().__init__()
        self.heads = heads
        self.scale = (dim // heads) ** -0.5

        self.to_qkv = nn.Linear(dim, dim * 3, bias=False)
        self.unify = nn.Linear(dim, dim)

    def forward(self, x):  # x: (B, T, C)
        B, T, C = x.shape
        qkv = self.to_qkv(x).chunk(3, dim=-1)
        q, k, v = map(lambda t: t.view(B, T, self.heads, C // self.heads).transpose(1, 2), qkv)
        scores = torch.matmul(q, k.transpose(-2, -1)) * self.scale
        weights = torch.softmax(scores, dim=-1)
        out = torch.matmul(weights, v)
        out = out.transpose(1, 2).reshape(B, T, C)
        return self.unify(out)

# ---------- Attention-enhanced CNN ----------

class EngagementCNNWithAttention(nn.Module):
    def __init__(self, input_dim=1434, num_classes=3, dropout=0.3):
        super().__init__()
        self.conv_layers = nn.Sequential(
            nn.Conv1d(input_dim, 256, kernel_size=3, padding=1),
            nn.ReLU(),
            nn.BatchNorm1d(256),
            nn.Conv1d(256, 128, kernel_size=3, padding=1),
            nn.ReLU(),
            nn.BatchNorm1d(128),
            nn.Conv1d(128, 64, kernel_size=3, padding=1),
            nn.ReLU(),
            nn.BatchNorm1d(64),
        )
        self.global_pool = nn.AdaptiveAvgPool1d(10)  # (B, 64, 10)
        self.attn = SelfAttention(dim=64)
        self.head = nn.Sequential(
            nn.Flatten(),
            nn.LayerNorm(64 * 10),
            nn.ReLU(),
            nn.Dropout(dropout),
            nn.Linear(64 * 10, num_classes),
            nn.Sigmoid()
        )

    def forward(self, x):  # x: (B, F)
        x = x.unsqueeze(-1)             # (B, F, 1)
        x = self.conv_layers(x)         # (B, 64, 1)
        x = self.global_pool(x)         # (B, 64, 10)
        x = x.transpose(1, 2)           # (B, 10, 64)
        x = self.attn(x)                # (B, 10, 64)
        x = x.transpose(1, 2)           # (B, 64, 10)
        return self.head(x)             # (B, 3)

# ---------- Train Function ----------

def train_model(train_loader, val_loader, model, device, epochs=10, save_dir='.', prefix='cnn_attn_model'):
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

    last_path = os.path.join(save_dir, f"checkpoint_last_{prefix}.pt")
    torch.save(model.state_dict(), last_path)
    print(f"📦 Last model saved after all epochs: {last_path}")

# ---------- Main ----------

def main():
    data_dir = 'extracted_image_cnn/did'
    batch_size = 16
    epochs = 30
    save_dir = '.'
    model_prefix = 'cnn_attn_model'
    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')

    image_paths = sorted([p for p in glob(os.path.join(data_dir, "*.png"))])
    label_paths = [p.replace(".png", "_label.csv") for p in image_paths]
    image_label_pairs = [(img, lbl) for img, lbl in zip(image_paths, label_paths) if os.path.exists(lbl)]

    random.shuffle(image_label_pairs)
    split_idx = int(0.7 * len(image_label_pairs))
    train_pairs = image_label_pairs[:split_idx]
    val_pairs = image_label_pairs[split_idx:]

    print(f"✅ 총 {len(image_label_pairs)} 샘플 중 {len(train_pairs)} 학습 / {len(val_pairs)} 검증")

    train_loader = DataLoader(FaceMeshFromImageDataset(train_pairs), batch_size=batch_size, shuffle=True)
    val_loader = DataLoader(FaceMeshFromImageDataset(val_pairs), batch_size=batch_size, shuffle=False)

    model = EngagementCNNWithAttention().to(device)
    train_model(train_loader, val_loader, model, device, epochs=epochs, save_dir=save_dir, prefix=model_prefix)

if __name__ == '__main__':
    main()
