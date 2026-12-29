"""Recall the first sign after a stream of irrelevant signs."""
import torch
from torch import nn


def sample(n, length=8):
    signs = torch.randint(2, (n, length))
    # Channel 0 carries the sign. Channel 1 marks the time to remember.
    marker = torch.zeros_like(signs)
    marker[:, 0] = 1
    return torch.stack((2 * signs - 1, marker), dim=-1).float(), signs[:, 0]


class RecallRNN(nn.Module):
    def __init__(self, width=16):
        super().__init__()
        self.input = nn.Linear(2, width)
        self.recurrent = nn.Linear(width, width, bias=False)
        self.readout = nn.Linear(width, 2)

    def forward(self, x, reset_at=None):
        h = x.new_zeros(x.size(0), self.recurrent.in_features)
        states = []
        for t, item in enumerate(x.unbind(dim=1)):
            if t == reset_at:
                h = torch.zeros_like(h)
            h = torch.tanh(self.input(item) + self.recurrent(h))
            states.append(h)
        return self.readout(h), torch.stack(states, dim=1)
