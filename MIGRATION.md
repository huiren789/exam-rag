# ExamRAG 迁移指南 —— 一套骨架，三类岗位场景

> 这份文档回答一个问题：**「课程问答」这个项目，凭什么能适配知识库问答、Agent 效果评测、Bad Case 归因这些岗位要求？**
> 答案不是"我们做了三个产品"，而是：可复用的是**检索 / 溯源 / 拒答的骨架**和**可复现的评测方法**。

## 0. 这份文档怎么用

全文用三层标注，请不要把三层混为一谈：

| 标注 | 含义 | 能不能写进简历「已实现」 |
| --- | --- | --- |
| **现有能力** | 仓库里已有代码与运行记录，可当场核对 | 可以，附文件路径 |
| **可迁移做法** | 照本文步骤改造即可，是方法不是现成功能 | 只能写"具备迁移思路 / 可复用的骨架" |
| **后续规划** | 尚未实现 | **不能写成已具备**，只能写在 Roadmap |

> ⚠️ **边界前置**：本项目**不是 Agent 评测平台**，没有多步轨迹 / 工具调用评测；也**没有 Bad Case 自动归因工具**。现有评测是检索层 24 题自制小样本，指标带样本量，不外推为成功率或模型准确率。

---

## 1. 通用底座：为什么这套骨架可迁移

五个可复用部件，全部在 `examrag/` 下：

| 部件 | 文件 | 可复用的点 |
| --- | --- | --- |
| 统一检索契约 | `examrag/smart.py` 的 `RetrieveFn`（第 20 行）、`smart_context`（第 104 行） | 三种检索器同一签名，策略层（查询改写 / 重难点汇总 / 并列概念拆分）对检索器无感知 |
| 检索器选择单点 | `examrag/service.py` 的 `_retriever`（第 22 行） | 词面 / TF-IDF / embedding 只在这一处切换，迁移时只改这里 |
| 领域模型 | `examrag/models.py` 的 `Chunk`（第 21 行）、`tags_of`、`evidence_sentences` | 资料块统一为"标签 + 正文"，依据句可回溯到原文 |
| 业务编排 | `examrag/service.py` 的 `prepare_question`（第 96 行）、`answer_question`、`retrieve_only` | 检索与模型调用解耦，`ask_fn` 可注入，离线 dry-run 与真实调用同一条链路 |
| 评测骨架 | `examrag/evaluate.py`、`examrag/evalgen.py` | 用例 JSON 驱动、四维指标、确定性桩、逐条日志 |

**置信边界**在 `examrag/config.py`：`LEXICAL_HIT_SCORE = 5.0`、`SEMANTIC_HIT_SCORE = 0.08`、`VECTOR_HIT_SCORE = 0.25`（第 103–105 行）。换检索器必须同步换阈值，`service._hit_threshold` 已处理。资料路径由 `config.resolve_material`（第 216 行）统一解析，支持 `EXAMRAG_MATERIAL` 与 `--material` 覆盖。

---

## 2. 场景一：知识库问答（最直接的迁移）

**拿这块**
- 检索：`examrag/retrieval.py`、`examrag/semantic.py`、`examrag/vector.py`，统一经 `service._retriever` 注入。
- 编排：`service.prepare_question`、`service.evidence_for_question`（第 52 行）、`service.retrieve_only`。
- 证据链：`models.evidence_sentences` 从原文抽最相关句，`question_prompt` 强制"只用资料 + 注明依据 + 没有就拒答"。

**怎么改**
1. 换语料：把 `data/material.txt` 换成你的知识库文本，保留【掌握·知识点名称】/【理解·…】/【了解·…】的块格式。标签是解析器的锚点，**不要翻译成英文**；非教学场景可把它们当作"高/中/低优先级"使用。
2. PDF / Word：`pip install -e ".[import]"` 后 `python -m examrag --import 手册.pdf`，生成的是**待人工核定草稿**（无标签段落一律标【了解·待标注】），核定后再并入资料文件。扫描版需先 OCR。
3. 指定资料：`--material my.txt` 或环境变量 `EXAMRAG_MATERIAL=my.txt`；`top_k` 与命中阈值按新语料调 `config.py`。
4. 不调用模型也能验收：`python -m examrag -q "你的问题" --dry-run`，只看检索结果和提示词。

**数据路径**
- `data/material.txt`（112 个带标签块 + 6 行章节标题）
- `examples/demo_question.txt`、`examples/demo_exam.txt`

**边界（现有能力不含）**
- 无多轮上下文：每个问题独立检索；无权限 / 租户隔离；无增量索引，换资料是整文件替换。
- 依据句按中文标点做启发式切分，跨句断言可能定位不准。
- 提示词面向中文课程场景（`config.SYSTEM_PROMPT`），迁移到其他领域需要改写提示词，这属于**可迁移做法**。

---

## 3. 场景二：Agent 效果评测（评的是「检索 → 拒答 → 依据标注」链路）

**拿这块**
- `examrag/evalgen.py`：`run_extended`（第 87 行）的 `ask_fn` 注入点、`make_stub_ask`（第 41 行）确定性桩、`summarize_extended`（第 172 行）分组指标。
- `examrag/evaluate.py` 的 CLI：`--cases`（第 99 行，自定义评测集）、`--extended`（第 101 行，四维）、`--ask real|offline`（第 102 行）、`--json`（第 100 行）、`--log`（第 106 行，逐条记录）。

**怎么改**
1. 复制 `examples/eval_cases.json` 的结构，把每条用例改写成你的任务：
   ```json
   {"id":"T01","question":"任务描述","type":"hit|refuse|trace|exam",
    "expected":["期望命中的块标签"],"should_refuse":false,
    "evidence_keywords":["依据中应出现的词"]}
   ```
   `question` 由"问题"改为"任务描述"，`expected` 由"期望块"改为"期望行为对应块"，`type` 保留四维分类。
2. 用 `--cases 你的集.json` 指向新集；先用 `--ask offline` 跑确定性桩对齐口径，再用 `--ask real` 接真实模型。
3. 真实分支注入你自己的 Agent：把你的 callable 作为 `ask_fn` 传给 `run_extended`，签名是 `(prompt: str) -> str`。这样指标口径与桩分支完全一致，可直接对比。
4. 逐条记录用 `--log` 写到**仓库外临时路径**，避免覆盖 `examples/eval_run_offline.txt` 这类受控文件。

**数据路径**
- `examples/eval_cases.json`（24 题：10 命中 / 6 拒答 / 4 溯源 / 4 出题）
- `examples/eval_cases_legacy9.json`（9 题历史基线，**不是当前口径**）
- `examples/eval_cases_real6.json`（6 题真实抽检）
- `examples/eval_report.md`、`examples/eval_baseline.md`

**边界（不要越界宣称）**
- 评的是单轮问答链路，**不是多步 Agent 轨迹 / 工具调用 / 规划能力评测**；这部分**尚未实现**。
- 24 题是自制小样本，指标只用于同口径回归对比，不代表真实场景成功率。
- 真实批量调用曾遇服务商 180 秒超时，超时按失败记录，不静默重试。

---

## 4. 场景三：Bad Case 归因（靠日志 + 人工四层定位）

**拿这块**
- `examrag/evalgen.py` 的 `write_run_log`（第 204 行）写逐条原始记录；失败用例不删、密钥不写。
- 逐条字段（第 213–223 行）：`id`、`type`、`question`、`expected`、`retrieved`、`rank`、`best_score`、`refused`、`should_refuse`、`evidence`、`answer`。

**怎么改（四层归因法）**
1. **召回层**：`rank` 为空或 `best_score` 低于该模式阈值（`config.py` 第 103–105 行）→ 换检索器（词面 / TF-IDF / embedding）、调阈值、检查资料块是否被切碎。
2. **判定层**：`refused` 与 `should_refuse` 不一致 → 该拒答却作答，或该作答却拒答；调阈值或收紧 `service.question_prompt` 的指令。
3. **溯源层**：`evidence` 为空或依据句不含 `evidence_keywords` → 切句启发式失灵或关键词改写过度；检查 `models.evidence_sentences`。
4. **生成层**：前三层都正常但 `answer` 质量差 → 模型或提示词问题；检查 `config.get_system_prompt()` 与 `EXAMRAG_BASE_URL` / 模型配置。

每轮改动记录前后指标到 `examples/iteration_log.md` 这样的文件，让归因可追溯。

**数据路径**
- `examples/eval_run_offline.txt`、`examples/eval_run_real.txt`
- `examples/eval_report.md`、`examples/iteration_log.md`

**边界（不要越界宣称）**
- **没有自动归因器，也没有看板**；上述四层是人工读日志的方法论，属于"可迁移做法"。
- 归因结论是定性判断，不产出百分比；不要把它包装成自动化评测工具。

---

## 5. 三层标注总表（与 README 首屏一致）

| 迁移场景 | 现有能力（已实现） | 可迁移做法（本文方法，非现成产品） | 后续规划（未做，勿宣称） |
| --- | --- | --- | --- |
| 知识库问答 | 三检索器统一 `retrieve_fn` 契约；逐句依据；明确拒答；`data/material.txt` 可整体替换 | 换语料与标签体系，沿用 `service.prepare_question` 与证据链，阈值调 `config.py` | 多轮上下文、权限 / 租户隔离、增量索引 |
| Agent 效果评测 | 24 题四维评测集；`evalgen.run_extended` 的 `ask_fn` 注入点与确定性桩；逐条日志 | 把 `question → expected` 改写为「任务 → 期望行为」，注入自己的 Agent callable，复用四维指标口径 | 多步 Agent 轨迹 / 工具调用评测**目前没有** |
| Bad Case 归因 | `eval_run_offline.txt` / `eval_run_real.txt` 逐条记录 rank / 检索分 / 是否拒答 / 依据句，失败用例不删 | 按日志字段人工四层归因：召回层 / 判定层 / 溯源层 / 生成层 | 自动归因器 / 看板**目前没有** |

---

## 6. 不要越界的话术

| 可以说 | 不能说 |
| --- | --- |
| 「RAG＋评测体系的 AI 应用，骨架可迁移到三个场景」 | 「已完成 Agent 评测平台 / 通用评测框架」 |
| 「24 题四维评测 + 6 题真实抽检，107 测试全绿」 | 「准确率 / 成功率 92%」「用户满意度 XX%」 |
| 「逐条日志支持人工 Bad Case 归因」 | 「Bad Case 自动归因工具 / 看板已实现」 |
| 「4 位同学真实试用反馈（定性转述）」 | 「11 位同学体验使用」「用户验证通过」 |
| 「9 题集是历史基线」 | 「当前评测是 9 题」「89 tests / 99 块 / 8 Release」 |

版本与数字口径以 [README.md](README.md) 与 [CHANGELOG.md](CHANGELOG.md) 为准；已知限制见 README「已知限制」一节。
