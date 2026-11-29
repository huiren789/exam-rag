# 评测基线与分支判定（2026-11-29 16:10）

本文件记录 v0.7.0 的改造前基线，供 v0.8.0 四维评测对比使用。**不是成功率预测**。

## 1. 测试基线

- 命令：`python -m unittest discover -s tests -t . -q`
- 结果：`Ran 107 tests ... OK`（Python 3.13.14，含 fastapi/httpx，API 测试实际运行）
- ruff / CI 状态：本次未重跑，改造后再对照。

## 2. 检索基线（9 题历史样本，top_k=3）

| 模式 | hit@1 | hit@3 | MRR |
| --- | ---: | ---: | ---: |
| 词面（默认） | 0.889 | 1.000 | 0.926 |
| TF-IDF（字符 bigram） | 0.556 | 0.889 | 0.685 |

口径：`examples/eval_cases.json` 的 9 条人工标注用例；2026-11-29 补齐第七章区分度资料块后重算。与补齐前的旧口径（词面 0.778 / 0.889 / 0.815，TF-IDF 0.556 / 1.000 / 0.741）不可直接比较。

## 3. 代金券探针结论

- 时间：2026-11-29，本机 `.env` 配置 `SILICONFLOW_API_KEY`（.gitignore 已忽略，密钥不入仓）。
- 方法：向默认 `EXAMRAG_BASE_URL`、`Qwen/Qwen3-8B` 发送**一次** `max_tokens=1` 的最小请求。
- 结果：`HTTP 200`，返回合法 `choices[0].message` 结构 → **奖励券可用于按量调用**。
- 决策：**走分支 A**——24 题四维评测使用真实模型输出；不做多轮重试，不引入 LLM-as-judge；不承诺单价或总费用。
- 安全：密钥未写入任何仓库文件、未出现在运行记录中；由于曾出现在聊天记录中，建议任务结束后在服务商后台轮换。

## 4. 改造前已知缺口（供 v0.8.0 对照）

1. `examples/eval_cases.json` 仅 9 题，只覆盖检索命中，无拒答 / 溯源 / 出题标注。
2. `examrag/evaluate.py` 只算 hit@1 / hit@3 / MRR，不评生成质量。
3. 「资料中未提及」仅靠提示词约束，无程序化记录与统计。
4. `examrag/config.py: SYSTEM_PROMPT` 写死课程名，与 README「换资料即可用于任何课程」矛盾。
5. `examples/api_examples.txt` 仍写 v0.5.1 / 99 块；`docs/adr/ADR-0003*` 仍用旧指标。
6. `assets/demo.png` 由 `assets/make_demo.py` 程序化绘制，非真实浏览器截图。
