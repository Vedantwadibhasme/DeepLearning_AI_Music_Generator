
import torch
import torch.nn as nn

class MusicLSTM(nn.Module):
    def __init__(
        self,
        input_size=3,
        hidden_size=256,
        num_layers=2,
        pitch_classes=88,
        duration_classes=100,
        velocity_classes=32
    ):
        super().__init__()

        self.lstm = nn.LSTM(
            input_size=input_size,
            hidden_size=hidden_size,
            num_layers=num_layers,
            batch_first=True,
            dropout=0.2
        )

        self.pitch_head = nn.Linear(hidden_size, pitch_classes)
        self.duration_head = nn.Linear(hidden_size, duration_classes)
        self.velocity_head = nn.Linear(hidden_size, velocity_classes)

    def forward(self, x):
        output, _ = self.lstm(x)

        pitch = self.pitch_head(output)
        duration = self.duration_head(output)
        velocity = self.velocity_head(output)

        return pitch, duration, velocity
