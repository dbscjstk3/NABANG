import os
import torch
import torch.nn as nn
from torch.utils.data import Dataset, DataLoader
import pandas as pd
import numpy as np
from tqdm import tqdm
from model import LSTMAttentionRegressor

# ====== 1. Dataset 클래스 정의 ======
class FaceLandmarkSequenceDataset(Dataset):
    def __init__(self, csv_file, seq_len=1):
        df = pd.read_csv(csv_file)
        data = df.values

        self.seq_len = seq_len
        self.inputs = []
        self.targets = []

        # 시계열 없음 → 임의의 dummy 시퀀스 구성
        for i in range(len(data)):
            x = data[i, :-1].astype(np.float32).reshape(1, -1)  # shape: (1, 1404)
            y = float(data[i, -1])  # label (0 or 1)
            self.inputs.append(torch.tensor(x))  # (seq_len=1, input_size)
            self.targets.append(torch.tensor([y], dtype=torch.float32))  # 회귀값

    def __len__(self):
        return len(self.inputs)

    def __getitem__(self, idx):
        return self.inputs[idx], self.targets[idx]

# ====== 2. LSTM 회귀 모델 정의 ======
# class LSTMAttentionRegressor(nn.Module):
#     def __init__(self, input_size=478 * 3, hidden_size=256, num_layers=2):
#         super().__init__()
#         self.lstm = nn.LSTM(input_size, hidden_size, num_layers, batch_first=True)
#         self.regressor = nn.Sequential(
#             nn.Linear(hidden_size, 64),
#             nn.ReLU(),
#             nn.Linear(64, 1),
#             nn.Sigmoid()  # 집중도 (0~1)
#         )

#     def forward(self, x):
#         _, (hn, _) = self.lstm(x)  # hn: (num_layers, batch, hidden)
#         out = hn[-1]  # 최종 layer의 출력
#         return self.regressor(out)

# ====== 3. 학습 함수 ======
from tqdm import tqdm  # 상단에 추가

def train_model(model, train_loader, val_loader, epochs=10, lr=1e-3, device='cuda', checkpoint_path="best_model.pth"):
    model.to(device)
    optimizer = torch.optim.Adam(model.parameters(), lr=lr)
    criterion = nn.MSELoss()

    # 체크포인트 로딩
    best_val_loss = float('inf')
    if os.path.exists(checkpoint_path):
        print("🔁 기존 체크포인트를 로드합니다.")
        model.load_state_dict(torch.load(checkpoint_path, map_location=device))
        model.eval()  # 혹시 추론에 쓰일 경우 대비

    for epoch in range(epochs):
        model.train()
        total_loss = 0

        train_bar = tqdm(train_loader, desc=f"Epoch {epoch+1} [Train]", unit="batch")
        for x, y in train_bar:
            x, y = x.to(device), y.to(device)
            pred = model(x)
            loss = criterion(pred, y)
            optimizer.zero_grad()
            loss.backward()
            optimizer.step()
            total_loss += loss.item()
            train_bar.set_postfix(loss=loss.item())

        avg_loss = total_loss / len(train_loader)

        # === 검증 ===
        model.eval()
        val_loss = 0
        with torch.no_grad():
            val_bar = tqdm(val_loader, desc=f"Epoch {epoch+1} [Val]  ", unit="batch")
            for x, y in val_bar:
                x, y = x.to(device), y.to(device)
                pred = model(x)
                loss = criterion(pred, y)
                val_loss += loss.item()
                val_bar.set_postfix(loss=loss.item())
        val_loss /= len(val_loader)

        print(f"📊 Epoch {epoch+1}: Train Loss={avg_loss:.4f}, Val Loss={val_loss:.4f}")

        # === 모델 저장 ===
        if val_loss < best_val_loss:
            best_val_loss = val_loss
            torch.save(model.state_dict(), checkpoint_path)
            print(f"✅ 모델 저장됨 (Epoch {epoch+1}, Val Loss={val_loss:.4f})")

# ====== 4. 실행부 ======
if __name__ == "__main__":
    train_csv = 'assets/preprocessed/train_set.csv'
    val_csv = 'assets/preprocessed/test_set.csv'

    train_dataset = FaceLandmarkSequenceDataset(train_csv)
    val_dataset = FaceLandmarkSequenceDataset(val_csv)

    train_loader = DataLoader(train_dataset, batch_size=32, shuffle=True)
    val_loader = DataLoader(val_dataset, batch_size=32)

    # 모델 생성
    model = LSTMAttentionRegressor()

    # 학습 (체크포인트 지원)
    train_model(model, train_loader, val_loader, epochs=20, lr=1e-3, checkpoint_path="assets/result/best_model.pth")