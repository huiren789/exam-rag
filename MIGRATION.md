# ExamRAG 迁移指南 —— 一套骨架，三类岗位场景

这套项目可复用的是**检索 / 溯源 / 拒答的骨架**与**可复现的评测方法**。本指南给出三个岗位场景的改造路径：拿哪块代码、怎么改、数据在哪、能力边界是什么。

| 场景 | 对应岗位要求 |
| --- | --- |
| 知识库问答 | 企业知识库、文档问答、内部助手类岗位 |
| Agent 效果评测 | AI 应用测试、模型评测、质量保障类岗位 |
| Bad Case 归因 | AI 产品运营、体验优化、数据分析类岗位 |

可先读 [README.md](README.md) 首屏的迁移速览，再看这里的具体配方。

---

## 0. 通用底座：为什么这套骨架可迁移

五个可复用部件，全部在 `examrag/` 下：

| 部件 | 文件 | 可复用的点 |
| --- | --- | --- |
| 统一检索契约 | `examrag/smart.py` 的 `RetrieveFn`、`smart_context` | 三种检索器同一签名，策略层（查询改写 / 重难点汇总 / 并列概念拆分）对检索器无感知 |
| 检索器选择单点 | `examrag/service.py` 的 `_retriever` | 词面 / TF-IDF / embedding 只在这一处切换，迁移时只改这里 |
| 领域模型 | `examrag/models.py` 的 `Chunk`、`tags_of`、`evidence_sentences` | 资料块统一为"标签 + 正文"，依据句可回溯到原文 |
| 业务编排 | `examrag/service.py` 的 `prepare_question`、`answer_question`、`retrieve_only` | 检索与模型调用解耦，`ask_fn` 可注入，离线 dry-run 与真实调用同一条链路 |
| 评测骨架 | `examrag/evaluate.py`、`examrag/evalgen.py` | 用例 JSON 驱动、四维指标、确定性桩、逐条日志 |
| 单步决策层 | `examrag/agent.py` 的 `decide`、`run_agent` | 三分支动作（retrieve / query / refuse）与可核对轨迹，决策与回答共用注入的 `ask_fn` |

置信边界在 `examrag/config.py`：`LEXICAL_HIT_SCORE`、`SEMANTIC_HIT_SCORE`、`VECTOR_HIT_SCORE`。换检索器必须同步换阈值，`service._hit_threshold` 已处理。资料路径由 `config.resolve_material` 统一解析，支持 `EXAMRAG_MATERIAL` 与 `--material` 覆盖。

---

## 1. 场景一：知识库问答

**拿这块**
- 检索：`examrag/retrieval.py`、`examrag/semantic.py`、`examrag/vector.py`，统一经 `service._retriever` 注入。
- 编排：`service.prepare_question`、`service.evidence_for_question`、`service.retrieve_only`。
- 证据链：`models.evidence_sentences` 从原文抽最相关句，`question_prompt` 强制"只用资料 + 注明依据 + 没有就拒答"。

**怎么改**
1. 换语料：把 `data/material.txt` 换成你的知识库文本，保留【掌握·知识点名称】/【理解·…】/【了解·…】的块格式。标签是解析器的锚点，**不要翻译成英文**；非教学场景可把它们当作"高/中/低优先级"使用。
2. PDF / Word：`pip install -e ".[import]"` 后 `python -m examrag --import 手册.pdf`，生成的是**待人工核定草稿**（无标签段落一律标【了解·待标注】），核定后再并入资料文件。扫描版需先 OCR。
3. 指定资料：`--material my.txt` 或环境变量 `EXAMRAG_MATERIAL=my.txt`；`top_k` 与命中阈值按新语料调 `config.py`。
4. 不调用模型也能验收：`python -m examrag -q "你的问题" --dry-run`，只看检索结果和提示词。

**数据路径**
- `data/material.txt`（117 个资料块：111 个带标签 + 6 行章节标题）
- `examples/demo_question.txt`、`examples/demo_exam.txt`

**能力边界**
- 单轮问答：每个问题独立检索，无多轮上下文、权限 / 租户隔离、增量索引。
- 依据句按中文标点做启发式切分，跨句断言可能定位不准。
- 提示词面向中文课程场景（`config.SYSTEM_PROMPT`），迁移到其他领域需要改写提示词。

---

## 2. 场景二：Agent 效果评测

评的是「检索 → 拒答 → 依据标注」链路；`agent.py` 额外提供单步三分支决策的可核对轨迹。

**拿这块**
- `examrag/evalgen.py`：`run_extended` 的 `ask_fn` 注入点、`make_stub_ask` 确定性桩、`summarize_extended` 分组指标。
- `examrag/evaluate.py` 的 CLI：`--cases`（自定义评测集）、`--extended`（四维）、`--ask real|offline`、`--json`、`--log`（逐条记录）。
- `examrag/agent.py`：`decide` 输出结构化动作，`run_agent` 组装轨迹，供单步决策评测复用。

**怎么改**
1. 复制 `examples/eval_cases.json` 的结构，把每条用例改写成你的任务：
   ```json
   {"id":"T01","question":"任务描述","type":"hit|refuse|trace|exam",
    "expected":["期望命中的块标签"],"should_refuse":false,
    "evidence_keywords":["依据中应出现的词"]}
   ```
   `question` 由"问题"改为"任务描述"，`expected` 由"期望块"改为"期望行为对应块"，`type` 保留四维分类。
2. 用 `--cases 你的集.json` 指向新集；先用 `--ask offline` 跑确定性桩对齐口径，再用 `--ask real` 接真实模型。
3. 接入你自己的 Agent：把你的 callable 作为 `ask_fn` 传给 `run_extended`，签名是 `(prompt: str) -> str`。这样指标口径与桩分支完全一致，可直接对比。
4. 逐条记录用 `--log` 写到仓库外的临时路径；如需纳入版本管理，另建受控文件，不要覆盖现有评测记录。

**数据路径**
- `examples/eval_cases.json`（24 题：10 命中 / 6 拒答 / 4 溯源 / 4 出题）
- `examples/eval_cases_real6.json`（6 题真实抽检）
- `examples/eval_report.md`、`examples/eval_baseline.md`
- `docs/agent-demo.md`（单步决策设计与证据链）

**能力边界**
- 评测集为自制小样本，指标用于同口径回归对比，不代表真实场景成功率。
- 现有决策层是单步三分支路由，可评动作选择与轨迹可核对性；多步 Agent 轨迹 / 工具调用评测在 Roadmap 中。

---

## 3. 场景三：Bad Case 归因

按逐条日志做四层人工定位：召回层 → 判定层 → 溯源层 → 生成层。

**拿这块**
- `examrag/evalgen.py` 的 `write_run_log` 写逐条原始记录；失败用例不删、密钥不写。
- 逐条字段：`id`、`type`、`question`、`expected`、`retrieved`、`rank`、`best_score`、`refused`、`should_refuse`、`evidence`、`answer`。

**怎么改（四层归因法）**
1. **召回层**：`rank` 为空或 `best_score` 低于该模式阈值（`config.py`）→ 换检索器（词面 / TF-IDF / embedding）、调阈值、检查资料块是否被切碎。
2. **判定层**：`refused` 与 `should_refuse` 不一致 → 该拒答却作答，或该作答却拒答；调阈值或收紧 `service.question_prompt` 的指令。
3. **溯源层**：`evidence` 为空或依据句不含 `evidence_keywords` → 切句启发式失灵或关键词改写过度；检查 `models.evidence_sentences`。
4. **生成层**：前三层都正常但 `answer` 质量差 → 模型或提示词问题；检查 `config.get_system_prompt()` 与 `EXAMRAG_BASE_URL` / 模型配置。

归因结论按层记录到 `examples/iteration_log.md` 这样的文件，让每轮改动可追溯。

**数据路径**
- `examples/eval_run_offline.txt`、`examples/eval_run_real.txt`
- `examples/eval_report.md`、`examples/iteration_log.md`

**能力边界**
- 四层归因是读日志的方法论；自动归因器与看板在 Roadmap 中。
- 归因结论是定性判断，不产出百分比。

---

## 4. 迁移速览表（与 README 首屏一致）

| 迁移场景 | 已实现能力（可核对） | 迁移方法 |
| --- | --- | --- |
| 知识库问答 | 三检索器统一 `retrieve_fn` 契约；逐句依据；明确拒答；`data/material.txt` 可整体替换 | 换语料与标签体系，沿用 `service.prepare_question` 与证据链，阈值调 `config.py` |
| Agent 效果评测 | 24 题四维评测集；`evalgen.run_extended` 的 `ask_fn` 注入点与确定性桩；逐条日志；单步三分支路由 | 把 `question → expected` 改写为「任务 → 期望行为」，注入自己的 Agent callable，复用四维指标口径 |
| Bad Case 归因 | `eval_run_offline.txt` / `eval_run_real.txt` 逐条记录 rank / 检索分 / 是否拒答 / 依据句，失败用例不删 | 按日志字段人工四层归因：召回层 / 判定层 / 溯源层 / 生成层 |

版本与数字口径以 [README.md](README.md) 为准；已知限制见 README「已知限制」一节。
