# 从零实现大模型常考组件

| 组件 | 测试验证了什么 |
| --- | --- |
| 多头注意力 + KV Cache | 逐 token 解码与整段计算结果一致；看不到未来 token |
| LoRA | 初始输出与原模型相同；原权重不更新 |
| Top-p 采样 | 保留跨过阈值的那个 token |
| DPO 损失 | 策略与参考模型相同时等于 ln 2 |
| BPE、RRF | 合并顺序；多路排名融合 |

```bash
pip install torch pytest
cd phase4-deep-learning/code
pytest -q
```

原理讲解见 [AI 学习指南第 14 章](../../ai-guide/14-coding-system-design.md)。
