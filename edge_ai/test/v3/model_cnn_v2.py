import torch
import torch.nn as nn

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