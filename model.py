import torch
import torch.nn as nn


# class MatrixSnakeNet(nn.Module):
#     def __init__(self, input_channels=1, grid_size=20, num_actions=3):
#         super().__init__()

#         self.cnn = nn.Sequential(
#             nn.Conv2d(input_channels, 32, kernel_size=3, padding=1),  # (1 → 32)
#             nn.ReLU(),
#             nn.Conv2d(32, 64, kernel_size=3, padding=1),  # (32 → 64)
#             nn.ReLU(),
#             nn.Conv2d(64, 64, kernel_size=3, padding=1),  # (64 → 64)
#             nn.ReLU(),
#         )

#         flattened_size = grid_size * grid_size * 64  # Will reduce with pooling
#         self.fc = nn.Sequential(
#             nn.Flatten(),
#             nn.Linear(64 * grid_size * grid_size, 256),
#             nn.ReLU(),
#             nn.Linear(256, num_actions),
#         )

#     def forward(self, x):
#         x = self.cnn(x)  # input shape: (B, 1, grid_size, grid_size)
#         return self.fc(x)


class MatrixSnakeNet(nn.Module):
    def __init__(self, input_channels=1, grid_size=20, num_actions=3):
        super().__init__()

        self.grid_size = grid_size

        self.cnn = nn.Sequential(
            nn.Conv2d(input_channels, 256, kernel_size=3, padding=1),
            nn.ReLU(),
            nn.Conv2d(256, 256, kernel_size=3, padding=1),
            nn.ReLU(),
            nn.Conv2d(256, 128, kernel_size=3, padding=1),
            nn.ReLU(),
            nn.Conv2d(128, 64, kernel_size=3, padding=1),
            nn.ReLU(),
            nn.Conv2d(64, 32, kernel_size=3, padding=1),
            nn.ReLU(),
            nn.Conv2d(32, 16, kernel_size=3, padding=1),
            nn.ReLU(),
        )

        self.fc = nn.Sequential(
            nn.Flatten(),
            nn.Linear(16 * grid_size * grid_size, 256),  # ❗ Fixed from 64 → 16
            nn.ReLU(),
            nn.Linear(256, num_actions),
        )

    def forward(self, x):
        x = self.cnn(x)  # shape: (B, 16, 20, 20)
        return self.fc(x)  # shape: (B, num_actions)
