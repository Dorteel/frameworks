"""A single causal decoder block trained to copy random symbol sequences."""
import math

import torch
from torch import nn


def sample(n, length=4, symbols=6):
    words = torch.randint(symbols, (n, length))
    sep = torch.full((n, 1), symbols)
    # At the separator predict the first symbol, then predict the remaining ones.
    inputs = torch.cat((words, sep, words[:, :-1]), dim=1)
    return inputs, words


class CausalAttention(nn.Module):
    def __init__(self, width, heads):
        super().__init__()
        if width % heads:
            raise ValueError("Width must be divisible by head count")
        self.heads = heads
        self.qkv = nn.Linear(width, 3 * width)
        self.out = nn.Linear(width, width)

    def forward(self, x):
        b, t, d = x.shape
        # Each of q, k and v becomes [batch, head, time, head width].
        q, k, v = self.qkv(x).view(b, t, 3, self.heads, d // self.heads).unbind(2)
        q, k, v = (z.transpose(1, 2) for z in (q, k, v))
        scores = q @ k.transpose(-2, -1) / math.sqrt(k.size(-1))
        future = torch.ones(t, t, dtype=torch.bool, device=x.device).triu(1)
        weights = scores.masked_fill(future, -torch.inf).softmax(dim=-1)
        mix = (weights @ v).transpose(1, 2).reshape(b, t, d)
        return self.out(mix), weights


class CopyTransformer(nn.Module):
    def __init__(self, length=4, symbols=6, width=32, heads=2):
        super().__init__()
        self.token = nn.Embedding(symbols + 1, width)
        self.position = nn.Embedding(2 * length, width)
        self.norm1 = nn.LayerNorm(width)
        self.attn = CausalAttention(width, heads)
        self.norm2 = nn.LayerNorm(width)
        self.mlp = nn.Sequential(nn.Linear(width, 2 * width), nn.GELU(),
                                 nn.Linear(2 * width, width))
        self.readout = nn.Linear(width, symbols)

    def forward(self, tokens):
        positions = torch.arange(tokens.size(1), device=tokens.device)
        x = self.token(tokens) + self.position(positions)
        update, weights = self.attn(self.norm1(x))
        x = x + update
        x = x + self.mlp(self.norm2(x))
        return self.readout(x), weights

    @torch.no_grad()
    def generate(self, prompt, steps):
        for _ in range(steps):
            logits, _ = self(prompt)
            next_id = logits[:, -1].argmax(dim=-1, keepdim=True)
            prompt = torch.cat((prompt, next_id), dim=1)
        return prompt
