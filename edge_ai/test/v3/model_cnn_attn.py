import torch
import torch.nn as nn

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
