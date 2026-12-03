
from pathlib import Path
import numpy as np
import torch
import torch.nn as nn
from torch.utils.data import Dataset, DataLoader

from models.music_lstm import MusicLSTM

DATA_PATH = Path("backend/dataset/processed/maestro_sequences.npy")
MODEL_PATH = Path("backend/models/music_lstm.pth")

DEVICE = torch.device("cuda" if torch.cuda.is_available() else "cpu")

BATCH_SIZE = 128
EPOCHS = 20
LEARNING_RATE = 0.001

class MusicDataset(Dataset):
    def __init__(self, data):
        # Pitch 21-108 -> class 0-87
        # Duration 1-100 -> class 0-99
        # Velocity 0-127 -> class 0-31
        self.x = data[:, :-1, :].astype(np.float32)
        self.y = data[:, 1:, :].astype(np.int64)

        self.x[:, :, 0] -= 21
        self.x[:, :, 1] -= 1

        self.x[:, :, 0] /= 87
        self.x[:, :, 1] /= 99
        self.x[:, :, 2] /= 127

        self.y[:, :, 0] -= 21
        self.y[:, :, 1] -= 1
        self.y[:, :, 2] //= 4

    def __len__(self):
        return len(self.x)

    def __getitem__(self, idx):
        return (
            torch.tensor(self.x[idx], dtype=torch.float32),
            torch.tensor(self.y[idx], dtype=torch.long)
        )

def main():
    print("Device:", DEVICE)

    data = np.load(DATA_PATH)
    print("Dataset shape:", data.shape)

    dataset = MusicDataset(data)
    loader = DataLoader(
        dataset,
        batch_size=BATCH_SIZE,
        shuffle=True,
        num_workers=0
    )

    model = MusicLSTM().to(DEVICE)

    optimizer = torch.optim.Adam(
        model.parameters(),
        lr=LEARNING_RATE
    )

    criterion = nn.CrossEntropyLoss()

    for epoch in range(EPOCHS):
        model.train()
        total_loss = 0

        for x, y in loader:
            x = x.to(DEVICE)
            y = y.to(DEVICE)

            optimizer.zero_grad()

            pitch, duration, velocity = model(x)

            loss_pitch = criterion(
                pitch.reshape(-1, 88),
                y[:, :, 0].reshape(-1)
            )

            loss_duration = criterion(
                duration.reshape(-1, 100),
                y[:, :, 1].reshape(-1)
            )

            loss_velocity = criterion(
                velocity.reshape(-1, 32),
                y[:, :, 2].reshape(-1)
            )

            loss = loss_pitch + loss_duration + loss_velocity

            loss.backward()
            torch.nn.utils.clip_grad_norm_(
                model.parameters(), 1.0
            )

            optimizer.step()
            total_loss += loss.item()

        avg_loss = total_loss / len(loader)

        print(
            f"Epoch {epoch + 1}/{EPOCHS} "
            f"| Loss: {avg_loss:.4f}"
        )

        torch.save(model.state_dict(), MODEL_PATH)

    print("Training completed!")
    print("Model saved:", MODEL_PATH)

if __name__ == "__main__":
    main()
