import os
import numpy as np
import torch
import torch.nn as nn
from torch.utils.data import Dataset, DataLoader
from glob import glob
from tqdm import tqdm

# ---------- Dataset ----------

class FaceMeshSequenceDataset(Dataset):
    def __init__(self, data_dir):
        self.x_paths = sorted(glob(os.path.join(data_dir, '*.npy')))
        self.x_paths = [p for p in self.x_paths if not p.endswith('_label.npy')]

    def __len__(self):
        return len(self.x_paths)

    def __getitem__(self, idx):
        x_path = self.x_paths[idx]
        y_path = x_path.replace('.npy', '_label.npy')

        x = np.load(x_path)        # (150, 1434)
        y = np.load(y_path)        # (4,)

        y = y.astype(np.float32) / 3.0  # 🔹 0~3 → 0~1 정규화

        return torch.tensor(x, dtype=torch.float32), torch.tensor(y, dtype=torch.float32)

# ---------- Model ----------

class EngagementLSTM(nn.Module):
    def __init__(self, input_dim=1434, hidden_dim=256, num_layers=2, dropout=0.3):
        super().__init__()
        self.lstm = nn.LSTM(input_dim, hidden_dim, num_layers,
                            batch_first=True, bidirectional=True, dropout=dropout)
        self.attn = nn.Linear(hidden_dim * 2, 1)
        self.head = nn.Sequential(
            nn.LayerNorm(hidden_dim * 2),
            nn.ReLU(),
            nn.Dropout(dropout),
            nn.Linear(hidden_dim * 2, 4),
            nn.Sigmoid()                    # 0~1 출력 보장
        )

    def forward(self, x):
        lstm_out, _ = self.lstm(x)         # (B, T, 2H)
        attn_weights = torch.softmax(self.attn(lstm_out), dim=1)  # (B, T, 1)
        pooled = torch.sum(attn_weights * lstm_out, dim=1)        # (B, 2H)
        return self.head(pooled).squeeze(-1)                      # (B,)

# ---------- Train Function ----------

def train_model(train_loader, val_loader, model, device, epochs=10, save_path='best_model.pt'):
    criterion = nn.MSELoss()
    optimizer = torch.optim.AdamW(model.parameters(), lr=1e-3, weight_decay=1e-2)
    scheduler = torch.optim.lr_scheduler.ReduceLROnPlateau(
        optimizer, mode='min', factor=0.5, patience=3)
    best_val_loss = float('inf')

    for epoch in range(epochs):
        model.train()
        train_loss = 0
        for x, y in tqdm(train_loader, desc=f"[Train Epoch {epoch+1}]"):
            x, y = x.to(device), y.to(device).float()
            optimizer.zero_grad()
            out = model(x)  # (B, 4, 4)
            loss = criterion(out, y.float())
            loss.backward()
            optimizer.step()
            train_loss += loss.item()

        model.eval()
        val_loss = 0
        with torch.no_grad():
            for x, y in val_loader:
                x, y = x.to(device), y.to(device)
                out = model(x)
                loss = sum(criterion(out[:, i], y[:, i]) for i in range(4)) / 4
                val_loss += loss.item()

        avg_train = train_loss / len(train_loader)
        avg_val = val_loss / len(val_loader)
        scheduler.step(val_loss)
        print(f"Epoch {epoch+1}: Train Loss={avg_train:.4f}, Val Loss={avg_val:.4f}")

        # Save best model
        if avg_val < best_val_loss:
            best_val_loss = avg_val
            torch.save(model.state_dict(), save_path)
            print(f"✅ Model saved at epoch {epoch+1} (val loss improved)")

# ---------- Main ----------

def main():
    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')

    train_dataset = FaceMeshSequenceDataset('processed_train')
    val_dataset = FaceMeshSequenceDataset('processed_validation')

    train_loader = DataLoader(train_dataset, batch_size=32, shuffle=True)
    val_loader = DataLoader(val_dataset, batch_size=32, shuffle=False)

    model = EngagementLSTM().to(device)
    train_model(train_loader, val_loader, model, device, epochs=20, save_path='checkpoint_best_model.pt')

if __name__ == '__main__':
    main()
