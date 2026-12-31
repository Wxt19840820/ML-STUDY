# 第 8 章 主流大模型对比与选型

[← 上一章](./07-inference.md) · [目录](./README.md) · [下一章 →](./09-multimodal.md)

截至 2026 年 12 月，没有一个模型在所有任务上都最好。选型的可靠做法是：用自己的数据测，比较“完成一个任务的总成本”，而不只看单价和榜单。

## 8.1 闭源模型

价格为标准 API 价，单位是美元每百万 token，格式为输入 / 输出。

| 厂商 | 模型 | 上下文 | 价格 | 定位 |
| --- | --- | --- | --- | --- |
| Anthropic | Claude Fable 5.2 | 1M | 8 / 40 | 高难度推理与长程任务 |
| Anthropic | [Claude Opus 5.6](https://platform.claude.com/docs/en/models/opus-5-6/overview) | 1M | 4 / 20 | 长时间编码 Agent 与知识工作 |
| Anthropic | [Claude Sonnet 5.6](https://platform.claude.com/docs/en/models/sonnet-5-6/overview) | 1M | 2 / 10 | 速度与能力平衡 |
| Google | [Gemini 4 Carbon](https://swapbiswas.com/blog/gemini-4/) | 1M | 4 / 20 | 最强推理档 |
| Google | [Gemini 4 Neon](https://www.morphllm.com/gemini-api-pricing) | 1M | 3 / 15 | 深度与效率平衡 |
| Google | [Gemini Helium](https://swapbiswas.com/blog/gemini-4/) | 1M | 1.5 / 7.5 | 快速、高频任务 |
| OpenAI | [GPT-6.3 Astra](https://developers.openai.com/api/docs/models) | 1.05M | 8 / 40 | 旗舰，复杂推理与编码 |
| OpenAI | [GPT-6.2 Sol](https://dayahimour.org/en/blog/ai-models-comparison/) | 1.05M | 2 / 10 | 能力与成本平衡 |

GPT-6.3 Astra 的输入超过 27.2 万 token 后按[更高的长上下文价格](https://developers.openai.com/api/docs/pricing.md)计费。Gemini 三行和 GPT-6.2 Sol 的价格来自第三方整理，使用前请到官方定价页确认。

## 8.2 开放权重模型

| 模型 | 总参数 / 激活参数 | 上下文 | 架构看点 | 许可 |
| --- | --- | --- | --- | --- |
| [DeepSeek-V4-Pro](https://huggingface.co/blog/deepseekv4) | 1.6T / 49B | 1M | CSA + HCA 混合注意力、mHC、Muon | 见模型仓库 |
| [DeepSeek-V4-Flash](https://huggingface.co/blog/deepseekv4) | 284B / 13B | 1M | 同上，规模更小 | 见模型仓库 |
| [GLM-5.4](https://www.alekseialeinikov.com/en/blog/topics/ai/glm-5-4-explained-loop-transformer-coding-plan) | 754B / 约 32B | 1M | Loop Transformer：存 78 层，其中 28 层执行两遍 | 自定义，对大型服务商有限制 |
| [Kimi K3.1 Pro](https://huggingface.co/moonshotai/Kimi-K3.1-Pro) | 2.8T / 104B | 1M | 69 层 KDA + 24 层 Gated DSA | 自定义，对大型服务商有限制 |
| [Qwen4-35B-A3B](https://contabo.com/blog/what-is-qwen4/) | 35B / 3B，另有约 20B n-gram 嵌入 | 1M | 门控线性注意力 + 稀疏注意力 | Apache 2.0 |

**“开源”和“开放权重”不同。** 多数模型只公开权重，不公开训练数据和完整训练代码。商用前要逐条看许可。

## 8.3 从这些模型看架构趋势

- **MoE 成为大模型主流**：总参数上万亿，激活参数只占百分之几。
- **注意力走向混合**：多数层用压缩或线性注意力，少数层保留更精细的注意力。
- **百万上下文普及**：竞争点从“能不能放下”变成“放下之后能不能用好、成本多少”。
- **低精度成为默认**：FP8、FP4 从部署技巧变成训练时就考虑的格式。
- **复用计算**：GLM-5.4 让部分层执行两遍，用计算换参数量。
- **思考强度可调**：用同一个模型，按任务难度调节推理投入。

## 8.4 选型方法

1. 收集 50 到 200 个真实任务样本，写清楚判分标准。
2. 用一个强模型建立质量上限。
3. 逐步换成更便宜的模型，记录成功率、延迟、每任务总成本。
4. 检查硬约束：数据能否出境、能否私有化、许可是否允许商用。
5. 采用路由：简单任务走小模型，失败或高风险时升级到大模型。
6. 固定模型版本，升级前重跑评测。

**每任务成本公式**：（输入 token × 输入价 + 输出 token × 输出价）× 平均尝试次数 ÷ 成功率。单价低但经常重试的模型，总成本可能更高。

## 8.5 看榜单时要小心什么

- 题目可能已混入训练数据。
- 不同机构的测试设置不同，分数不能直接横比。
- 思考强度对分数和费用影响很大，要看是在哪一档测的。
- 人类偏好榜会受文风和长度影响，不等于正确率。

---

[← 上一章](./07-inference.md) · [目录](./README.md) · [下一章 →](./09-multimodal.md)
