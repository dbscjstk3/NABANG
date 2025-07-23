import torch
import torch.nn as nn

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