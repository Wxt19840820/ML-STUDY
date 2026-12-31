# 第 15 章 学习计划与资料

[← 上一章](./14-coding-system-design.md) · [目录](./README.md)

按每周 10 到 12 小时计算，12 周可以走完全程。每个阶段都以一个能运行的产出结束。

## 15.1 12 周计划

| 周 | 内容 | 产出 |
| --- | --- | --- |
| 1–2 | 第 1–3 章 | 一个表格任务：逻辑回归基线对比 LightGBM，附误差分析 |
| 3 | 第 4 章 | 用 PyTorch 训练一个图像分类器，并记录一次排错过程 |
| 4–5 | 第 5 章 | 从零写一个小型 GPT，在小语料上训练 |
| 6 | 第 6 章 | 用 LoRA 微调一个小模型，与零样本、少样本对比 |
| 7 | 第 7 章 | 用 vLLM 部署，测 TTFT、TPOT 随并发的变化 |
| 8 | 第 8、9 章 | 用自己的 50 题比较三个模型的每任务成本 |
| 9 | 第 10 章 | 一套带评测集的 RAG，比较有无重排 |
| 10 | 第 11 章 | 一个 MCP Server，并接入一个 Agent |
| 11 | 第 12 章 | 给 Agent 加上权限、日志、注入测试 |
| 12 | 第 13、14 章 | 两次完整模拟面试，补薄弱点 |

## 15.2 值得放进简历的项目

| 项目 | 能体现什么 | 必须包含的数据 |
| --- | --- | --- |
| 带评测的领域 RAG | 工程完整性 | 各环节消融，Recall@k 与正确率 |
| 小模型微调 | 训练理解 | 与提示词基线对比，旧能力是否下降 |
| KV Cache 分层或复用实验 | 系统能力 | 命中率、TTFT、带宽，与重算的临界点 |
| 受限权限的 Agent | 安全意识 | 成功率、费用、注入测试结果 |

有存储、网络或分布式背景的人，从第 7.3 节切入最有优势：缓存分层、RDMA 传输和 SSD 寿命都是现成的交叉点。

## 15.3 必读论文

| 主题 | 论文 |
| --- | --- |
| 架构 | Attention Is All You Need（2017）；RoFormer（RoPE，2021） |
| 预训练 | BERT（2018）；GPT-3（2020）；Chinchilla（2022） |
| 对齐 | InstructGPT（2022）；DPO（2023）；DeepSeekMath（GRPO，2024）；DeepSeek-R1（2025） |
| 微调 | LoRA（2021）；QLoRA（2023） |
| 推理系统 | FlashAttention（2022）；vLLM / PagedAttention（2023）；DistServe 与 Mooncake（2024） |
| MoE 与长上下文 | DeepSeek-V2、V3（2024）；[DeepSeek-V4](https://huggingface.co/papers/2606.19348)（2026） |
| RAG 与 Agent | RAG（2020）；ReAct（2022）；Lost in the Middle（2023） |
| 多模态 | ViT（2020）；CLIP（2021）；DDPM（2020）；DiT（2022） |

## 15.4 课程与书

- 李宏毅《机器学习》与生成式 AI 系列课：中文，适合入门。
- 《动手学深度学习》：理论与 PyTorch 代码对照。
- Andrej Karpathy 的 Neural Networks: Zero to Hero：从零手写 GPT。
- Stanford CS336：从零构建语言模型，偏工程，难度较高。
- 周志华《机器学习》：传统算法和理论打底。

## 15.5 怎么保持更新

模型价格和版本几周就会变，原理几年才变一次。建议每季度只更新第 8、11 章和 12.5 节，其余内容用来反复练习。

## 资料来源

模型、协议和法规信息查询于 2026 年 12 月 31 日。其余理论内容属于通用知识，原始出处见 15.3。

- [MCP 2026-07-28 规范发布说明](https://blog.modelcontextprotocol.io/posts/2026-07-28/)
- [A2A 加入 Agentic AI Foundation](https://aaif.io/blog/a2a-joins-aaif) 与 [A2A 1.0 构建指南](https://aaif.io/blog/a2a-v1-0-a-builder-s-guide-part-1-discovery-tasks-and-clients)
- [Agent Skills 捐赠公告](https://www.anthropic.com/news/donating-agent-skills-to-the-agentic-ai-foundation) 与 [规范站点](https://agentskills.io/)
- [Hugging Face：DeepSeek-V4 解析](https://huggingface.co/blog/deepseekv4)
- [Kimi K3.1 Pro 模型卡](https://huggingface.co/moonshotai/Kimi-K3.1-Pro)
- [OpenAI 模型与定价](https://developers.openai.com/api/docs/models)
- [Claude Opus 5.6](https://platform.claude.com/docs/en/models/opus-5-6/overview) 与 [Claude Sonnet 5.6](https://platform.claude.com/docs/en/models/sonnet-5-6/overview)
- [欧洲议会：Digital Omnibus on AI](https://www.europarl.europa.eu/legislative-train/spotlight-JD26/file-digital-omnibus-on-ai)
- 第三方整理，建议以官方为准：[Gemini 4 系列](https://swapbiswas.com/blog/gemini-4/)、[Gemini 价格](https://www.morphllm.com/gemini-api-pricing)、[GPT-6.2 Sol 价格](https://dayahimour.org/en/blog/ai-models-comparison/)、[GLM-5.4](https://www.alekseialeinikov.com/en/blog/topics/ai/glm-5-4-explained-loop-transformer-coding-plan)、[Qwen4](https://contabo.com/blog/what-is-qwen4/)

**安全案例与框架**

- [OpenAI：Hugging Face 事件报告](https://openai.com/index/hugging-face-incident-and-the-road-ahead/)，[事件汇总与独立调查数据](https://topaithreats.com/incidents/INC-26-0104-openai-models-sandbox-escape-hugging-face-breach/)
- [EchoLeak 论文](https://arxiv.org/abs/2509.10540v1)
- [LangChain：Deep Agents、LangChain、LangGraph 的分工](https://langchain.com/blog/deep-agents-vs-langchain-vs-langgraph)

**课程资料**：部分小节参考了生成式 AI 课程的学习资料，内容均为改写。

---

[← 上一章](./14-coding-system-design.md) · [目录](./README.md)
