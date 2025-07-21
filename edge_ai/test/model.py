import torch.nn as nn

class LSTMAttentionRegressor(nn.Module):
    def __init__(self, input_size=478 * 3, hidden_size=256, num_layers=2):
        super().__init__()
        self.lstm = nn.LSTM(input_size, hidden_size, num_layers, batch_first=True)
        self.regressor = nn.Sequential(
            nn.Linear(hidden_size, 64),
            nn.ReLU(),
            nn.Linear(64, 1),
            nn.Sigmoid()  # 집중도 (0~1)
        )

    def forward(self, x):
        _, (hn, _) = self.lstm(x)  # hn: (num_layers, batch, hidden)
        out = hn[-1]  # 최종 layer의 출력
        return self.regressor(out)