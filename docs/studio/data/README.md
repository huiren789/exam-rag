# ExamRAG Studio 演示数据说明

## 边界先行

本目录的数据由**本机真实运行**的 ExamRAG 代码生成，但页面是**纯静态演示**：

- ✅ 真实：资料块、检索排序、命中分数、拒答阈值判定、逐句依据、Agent 三分支决策与轨迹，全部来自 `examrag/` 的实际代码执行。
- ❌ 不含：线上模型调用、用户数据、多轮上下文。答案文本由 `AgentStub` 离线桩提供（页面显式标注「演示模式」）。

**不要**把本页当作线上推理服务；要看真实问答请运行 `python -m examrag.web`。

## 各文件来源

| 文件 | 生成方式 | 口径 |
| --- | --- | --- |
| `chunks.json` | `service.load_material()` 解析 `data/material.txt` | 117 块（111 个带【掌握/理解/了解】标签的知识点 + 6 块章节/说明）。旧文档写「112 带标签块」为历史快照，以本次实测 111 为准。 |
| `traces.json` | `examrag.agent.run_agent(..., ask_fn=AgentStub)` | 5 条真实链路：retrieve / query / refuse / retrieve(TF-IDF) / retrieve(溯源)。决策理由由离线桩给出，工具调用与证据由真实 service 产出。 |
| `retrieval.json` | `service.retrieve_only()` + `service._retriever(return_score=True)` | 4 题 × 词面/TF-IDF 两档。命中分数取检索器 `best`，阈值 `config.LEXICAL_HIT_SCORE=5.0` / `SEMANTIC_HIT_SCORE=0.08`。R4 拒答题两档均未过阈值（4.0 / 0.0686）。 |
| `eval.json` | `examples/eval_cases.json` | 24 题四维：命中 10 / 拒答 6 / 溯源 4 / 出题 4。自制小样本，只用于同口径回归，**不是成功率**。 |

生成脚本：`backup/gen_studio_data.py`（工作区临时目录，不入库）。

## 数字口径

- 测试数：2026-12-02 本机复跑 `python -m unittest discover -s tests -q` → **118 测试 OK**（含未提交的 Agent 层 11 个新测试）。历史 31 / 89 / 107 均为旧快照，不与本次相减。
- 不写「准确率 XX%」「成功率 XX%」；不把 24 题小样本外推。
- 4 位同学反馈为定性转述，不写「11 位用户体验」。
