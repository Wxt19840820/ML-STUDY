"""从零实现大模型常考组件：注意力 + KV Cache、LoRA、Top-p、DPO、BPE、RRF。

讲解见 ai-guide/14-coding-system-design.md，两处代码保持一致。
"""
import math
from collections import Counter, defaultdict

import torch
import torch.nn as nn
import torch.nn.functional as F


class MHA(nn.Module):
    def __init__(self, d, h):
        super().__init__()
        assert d % h == 0
        self.h, self.dk = h, d // h
        self.qkv = nn.Linear(d, 3 * d, bias=False)
        self.out = nn.Linear(d, d, bias=False)

    def forward(self, x, cache=None):
        B, T, D = x.shape
        q, k, v = [t.view(B, T, self.h, self.dk).transpose(1, 2)
                   for t in self.qkv(x).chunk(3, dim=-1)]
        if cache is not None:                      # 拼接历史 K、V
            k = torch.cat([cache[0], k], dim=2)
            v = torch.cat([cache[1], v], dim=2)
        S = k.size(2)
        score = q @ k.transpose(-2, -1) / math.sqrt(self.dk)
        # 第 i 行是绝对位置 S-T+i，只能看到不晚于自己的位置
        mask = torch.ones(T, S, dtype=torch.bool, device=x.device).tril(S - T)
        score = score.masked_fill(~mask, float("-inf"))
        y = score.softmax(-1) @ v
        y = y.transpose(1, 2).reshape(B, T, D)
        return self.out(y), (k, v)


class LoRALinear(nn.Module):
    def __init__(self, base, r=8, alpha=16):
        super().__init__()
        self.base = base.requires_grad_(False)     # 冻结原权重
        self.A = nn.Parameter(torch.randn(r, base.in_features) * 0.01)
        self.B = nn.Parameter(torch.zeros(base.out_features, r))
        self.scale = alpha / r

    def forward(self, x):
        return self.base(x) + (x @ self.A.T @ self.B.T) * self.scale


def sample(logits, temperature=1.0, top_p=0.9):
    if temperature == 0:
        return logits.argmax(-1, keepdim=True)
    probs = (logits / temperature).softmax(-1)
    p, idx = probs.sort(-1, descending=True)
    drop = p.cumsum(-1) - p >= top_p               # 保留跨过阈值的那个 token
    p = p.masked_fill(drop, 0)
    return idx.gather(-1, torch.multinomial(p, 1))


def dpo_loss(pi_w, pi_l, ref_w, ref_l, beta=0.1):
    # 四个输入都是整条回答的对数概率之和，形状 [batch]
    margin = (pi_w - ref_w) - (pi_l - ref_l)
    return -F.logsigmoid(beta * margin).mean()


def bpe_train(words, n_merges):
    vocab = Counter(tuple(w) for w in words)
    merges = []
    for _ in range(n_merges):
        pairs = Counter()
        for sym, f in vocab.items():
            for p in zip(sym, sym[1:]):
                pairs[p] += f
        if not pairs:
            break
        best = max(pairs, key=pairs.get)
        merges.append(best)
        new = Counter()
        for sym, f in vocab.items():
            out, i = [], 0
            while i < len(sym):
                if sym[i:i + 2] == best:
                    out.append(sym[i] + sym[i + 1])
                    i += 2
                else:
                    out.append(sym[i])
                    i += 1
            new[tuple(out)] += f
        vocab = new
    return merges

def rrf(rankings, k=60):
    score = defaultdict(float)
    for ranking in rankings:
        for rank, doc in enumerate(ranking, start=1):
            score[doc] += 1 / (k + rank)
    return sorted(score, key=score.get, reverse=True)
