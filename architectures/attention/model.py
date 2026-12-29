"""Read a value from a freshly shuffled key-value table."""
import math

import torch
from torch import nn
from torch.nn import functional as F


def sample(n, slots=5):
    keys = torch.rand(n, slots).argsort(dim=1)
    values = torch.rand(n, slots).argsort(dim=1)
    query = torch.randint(slots, (n,))
    answer = values[keys == query[:, None]]
    return (query, keys, values), answer


class Lookup(nn.Module):
    def __init__(self, slots=5, width=16, scoring="additive"):
        super().__init__()
        if scoring not in ("additive", "dot"):
            raise ValueError("Choose additive or dot")
        self.scoring = scoring
        self.query = nn.Embedding(slots, width)
        self.key = nn.Embedding(slots, width)
        if scoring == "additive":
            self.energy = nn.Linear(width, 1, bias=False)

    def forward(self, query, keys, values, temperature=1.0):
        if temperature <= 0:
            raise ValueError("Temperature must be positive")
        q = self.query(query)[:, None, :]  # batch x 1 x width
        k = self.key(keys)                # batch x slots x width
        if self.scoring == "additive":
            scores = self.energy(torch.tanh(q + k)).squeeze(-1)
        else:
            scores = (q * k).sum(-1) / math.sqrt(k.size(-1))
        weights = F.softmax(scores / temperature, dim=-1)
        # One-hot values make the weighted average a distribution over answers.
        v = F.one_hot(values, self.key.num_embeddings).to(weights.dtype)
        probabilities = (weights.unsqueeze(-1) * v).sum(dim=1)
        return probabilities.clamp_min(1e-12).log(), weights
