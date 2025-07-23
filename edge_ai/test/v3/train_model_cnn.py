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

        y = y.astype(np.float32) / 3.0

        return torch.tensor(x, dtype=torch.float32), torch.tensor(y, dtype=torch.float32)

# ---------- CNN Model ----------

class EngagementCNN(nn.Module):
    def __init__(self, input_dim=1434, num_classes=4, dropout=0.3):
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

    def forward(self, x):  # x: (B, T, F)
        x = x.permute(0, 2, 1)       # (B, F, T)
        x = self.conv_layers(x)     # (B, 64, T)
        x = self.global_pool(x)     # (B, 64, 1)
        return self.head(x)         # (B, 4)

# ---------- Train Function ----------

def train_model(train_loader, val_loader, model, device, epochs=10, save_path='best_model.pt'):
    criterion = nn.MSELoss()
    optimizer = torch.optim.AdamW(model.parameters(), lr=1e-3, weight_decay=1e-2)
    scheduler = torch.optim.lr_scheduler.ReduceLROnPlateau(optimizer, mode='min', factor=0.5, patience=3)
    best_val_loss = float('inf')

    for epoch in range(epochs):
        model.train()
        train_loss = 0
        for x, y in tqdm(train_loader, desc=f"[Train Epoch {epoch+1}]"):
            x, y = x.to(device), y.to(device).float()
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
            torch.save(model.state_dict(), save_path)
            print(f"✅ Model saved at epoch {epoch+1} (val loss improved)")

# ---------- Main ----------

def main():
    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')

    train_dataset = FaceMeshSequenceDataset('processed_train')
    val_dataset = FaceMeshSequenceDataset('processed_validation')

    train_loader = DataLoader(train_dataset, batch_size=32, shuffle=True)
    val_loader = DataLoader(val_dataset, batch_size=32, shuffle=False)

    model = EngagementCNN().to(device)
    train_model(train_loader, val_loader, model, device, epochs=20, save_path='checkpoint_best_cnn_model.pt')

if __name__ == '__main__':
    main()
