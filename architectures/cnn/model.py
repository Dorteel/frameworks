"""Recognize a horizontal or vertical stroke anywhere in a noisy image."""
import torch
from torch import nn


def sample(n, noise=0.25, size=12):
    label = torch.randint(2, (n,))
    image = noise * torch.randn(n, 1, size, size)
    # Choose the center so a five-pixel stroke stays inside the image.
    row, col = torch.randint(2, size - 2, (2, n))
    for offset in range(-2, 3):
        image[torch.arange(n), 0, row + offset * label, col + offset * (1 - label)] += 1
    return image, label


class StrokeCNN(nn.Module):
    def __init__(self, channels=8):
        super().__init__()
        self.conv = nn.Conv2d(1, channels, kernel_size=3)
        self.readout = nn.Linear(channels, 2)

    def forward(self, x):
        maps = self.conv(x).relu()
        # Retain the strongest match for each kernel, wherever it occurred.
        pooled = maps.amax(dim=(-2, -1))
        return self.readout(pooled), maps
