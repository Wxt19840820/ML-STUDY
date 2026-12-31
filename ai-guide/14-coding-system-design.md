# 第 14 章 手写代码与系统设计

[← 上一章](./13-interview-qa.md) · [目录](./README.md) · [下一章 →](./15-study-plan.md)

手写题最常考注意力、LoRA、采样和分词，系统设计最常考 RAG、推理服务和 Agent。本章代码均已在 PyTorch 2.16、Python 3.13 上运行通过。

## 14.1 带 KV Cache 的多头注意力

```python
import math, torch, torch.nn as nn, torch.nn.functional as F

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
```

**易错点**：带缓存时掩码是 T × S 的长方形，要偏移 S − T。验证方法是比较“一次算完”与“先算前缀再逐个算”，结果应一致。

## 14.2 LoRA

```python
class LoRALinear(nn.Module):
    def __init__(self, base, r=8, alpha=16):
        super().__init__()
        self.base = base.requires_grad_(False)     # 冻结原权重
        self.A = nn.Parameter(torch.randn(r, base.in_features) * 0.01)
        self.B = nn.Parameter(torch.zeros(base.out_features, r))
        self.scale = alpha / r

    def forward(self, x):
        return self.base(x) + (x @ self.A.T @ self.B.T) * self.scale
```

## 14.3 Top-p 采样

```python
def sample(logits, temperature=1.0, top_p=0.9):
    if temperature == 0:
        return logits.argmax(-1, keepdim=True)
    probs = (logits / temperature).softmax(-1)
    p, idx = probs.sort(-1, descending=True)
    drop = p.cumsum(-1) - p >= top_p               # 保留跨过阈值的那个 token
    p = p.masked_fill(drop, 0)
    return idx.gather(-1, torch.multinomial(p, 1))
```

## 14.4 DPO 损失

```python
def dpo_loss(pi_w, pi_l, ref_w, ref_l, beta=0.1):
    # 四个输入都是整条回答的对数概率之和，形状 [batch]
    margin = (pi_w - ref_w) - (pi_l - ref_l)
    return -F.logsigmoid(beta * margin).mean()
```

策略与参考模型完全相同时，损失应为 ln 2 ≈ 0.693，可以用来检查实现。

## 14.5 BPE 训练与 RRF

```python
from collections import defaultdict, Counter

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
                    out.append(sym[i] + sym[i + 1]); i += 2
                else:
                    out.append(sym[i]); i += 1
            new[tuple(out)] += f
        vocab = new
    return merges

def rrf(rankings, k=60):
    score = defaultdict(float)
    for ranking in rankings:
        for rank, doc in enumerate(ranking, start=1):
            score[doc] += 1 / (k + rank)
    return sorted(score, key=score.get, reverse=True)
```

## 14.6 系统设计一：企业知识库问答

1. **澄清需求**：文档量、更新频率、权限模型、峰值并发、能否使用外部 API。
2. **建库**：按格式解析，按结构切块，写入向量和关键词两种索引，带上权限与版本。
3. **查询**：改写问题，按权限过滤，混合召回，重排，生成带引用的回答。
4. **兼底**：证据不足时拒答或转人工。
5. **评测**：用真实问题建 100 条以上的评测集，每次改动都回归。
6. **运维**：监控延迟、拒答率、差评，把失败样本加入评测集。

## 14.7 系统设计二：推理服务容量估算

**题目**：80 亿参数模型（KV 参数同 7.2），单卡 80 GB 显存，平均每个序列 4K token，能并发多少？

| 项目 | 计算 | 结果 |
| --- | --- | --- |
| 可用显存 | 80 GB × 0.9 | 72 GB |
| 权重 FP16 | 80 亿 × 2 字节 | 约 16 GB |
| 运行时开销 | 预留 | 约 2 GB |
| KV 预算 | 72 − 16 − 2 | 54 GB |
| 每个序列 | 4096 × 128 KB | 0.5 GB |
| 并发上限 | 54 ÷ 0.5 | 约 108 个 |

这是显存上限，实际还要受延迟目标约束。**单流解码速度的粗略上限是“显存带宽 ÷ 权重大小”**：带宽 2 TB/s、权重 16 GB，约为每秒 125 个 token。

继续优化的顺序：前缀缓存，量化权重，量化 KV，把冷会话移到内存或 SSD，最后考虑 PD 分离和扩容。

## 14.8 系统设计三：客服 Agent

1. **分流**：常见问题走 RAG，查询类走只读工具，退款类走固定 Workflow。
2. **工具**：用 MCP 接入订单与工单，按最终用户的身份鉴权。
3. **限制**：退款超过阈值必须人工确认；写操作带幂等键。
4. **状态**：会话摘要存数据库，转人工时一并交接。
5. **评测**：用模拟用户跑典型场景，检查最终订单状态和政策遵守情况。
6. **降级**：模型或工具不可用时，直接转人工。

---

[← 上一章](./13-interview-qa.md) · [目录](./README.md) · [下一章 →](./15-study-plan.md)
