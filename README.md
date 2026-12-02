# ExamRAG — 一套 RAG ＋ 评测体系的 AI 应用，从课程问答长出来

[![tests](https://github.com/huiren789/exam-rag/actions/workflows/tests.yml/badge.svg)](https://github.com/huiren789/exam-rag/actions/workflows/tests.yml)
![Python 3.8+](https://img.shields.io/badge/Python-3.8%2B-blue)
![MIT](https://img.shields.io/badge/license-MIT-green)
[![Studio 演示](https://img.shields.io/badge/Studio-demo-blue)](https://huiren789.github.io/exam-rag/studio/) [![在线演示](https://img.shields.io/badge/demo-live-green)](https://examrag-demo.app.workbuddy.host/?sharecode=YTW7YFIS3R)
[![评测报告](https://img.shields.io/badge/评测报告-eval-blue)](examples/eval_report.md)
[![PRD](https://img.shields.io/badge/PRD-产品文档-teal)](PRD.md)
[![作品集入口](https://img.shields.io/badge/作品集-2分钟Agent演示-teal)](PORTFOLIO.md)

<div align="center">

<img src="assets/demo.png" alt="ExamRAG 演示：提问、检索与逐句依据" width="880">

**RAG ＋ 评测体系的 AI 应用 —— 一套可迁移的检索增强骨架**

它从「课程复习搭档」长出来：本地检索、逐句溯源、资料里没有就明确拒答；再用 **24 题四维评测**（命中 / 拒答 / 溯源 / 出题）把行为钉在可复现数据上。
同一套骨架可迁移到 **知识库问答 / Agent 效果评测 / Bad Case 归因** —— 下面按「现有能力 / 可迁移做法 / 后续规划」三层如实标注，不夸大。

[▶ 2 分钟 Agent 决策演示（42 镜头快切）](assets/demo-walkthrough.webm) — 问题进来 → Agent 判断 → 调用工具 → 答案＋溯源，一条走完（纯字幕、无旁白；BGM 待用户提供 CC0 无损 WAV 后补入）

[**Studio 互动演示（静态可点，三场景＋录屏）**](https://huiren789.github.io/exam-rag/studio/) ·
[在线演示（免密钥）](https://examrag-demo.app.workbuddy.host/?sharecode=YTW7YFIS3R) ·
[**迁移指南（三类岗位场景）**](MIGRATION.md) ·
[解决什么问题](#解决什么问题) ·
[30 秒换成你的课程](#30-秒换成你的课程) ·
[作品集入口](PORTFOLIO.md) ·
[Agent 决策设计说明](docs/agent-demo.md) ·
[评测报告](examples/eval_report.md) ·
[PRD](PRD.md) ·
[界面原型（在线）](https://examrag-prototype.app.workbuddy.host/?sharecode=RV44J2ZAG6)

</div>

**语言**：**中文** · [English](README_en.md) · [日本語](README_ja.md) · [한국어](README_ko.md) · [Español](README_es.md)

> **定位与迁移地图（三层标注）** —— 「现有能力」均可在本仓库核对；「可迁移做法」是照 [迁移指南](MIGRATION.md) 改的方法，不是已交付产品；「后续规划」尚未实现，请勿据此推断已完成。

| 迁移场景 | 现有能力（已实现，可核对） | 可迁移做法（照[迁移指南](MIGRATION.md)改，非现成产品） | 后续规划（未做，勿宣称已具备） |
| --- | --- | --- | --- |
| **知识库问答** | 词面 / TF-IDF / embedding 三检索器同一 `retrieve_fn` 契约；逐句依据；明确拒答；`data/material.txt` 可整体替换 | 换语料与标签体系，沿用 `service.prepare_question` 与证据链，三模式阈值见 `examrag/config.py` | 多轮上下文、权限 / 租户隔离、增量索引 |
| **Agent 效果评测** | 24 题四维评测集 `examples/eval_cases.json`；`evalgen.run_extended` 的 `ask_fn` 注入点与确定性桩；逐条日志；新增**单步三分支路由**（`retrieve` / `query` / `refuse`）与 5 个离线样例，设计说明见 [docs/agent-demo.md](docs/agent-demo.md) | 把 `question → expected` 改写为「任务 → 期望行为」，注入你自己的 Agent callable，复用四维指标口径与逐条日志 | 多步 Agent 轨迹 / 工具调用评测 —— **目前没有**；现有路由是单步决策，桩只证明代码路径跑通，不证明模型分类准确率 |
| **Bad Case 归因** | 逐条运行日志 `examples/eval_run_offline.txt` / `eval_run_real.txt` 记录命中排名、检索分、是否拒答、依据句，失败用例不删 | 按日志字段人工四层归因：`rank` / 检索分低 → 召回层；`refused` 与 `should_refuse` 不一致 → 判定层；依据句缺失 → 溯源层；答案差 → 生成层 | 自动归因器 / 看板 —— **目前没有专门工具**，靠人工读日志 |

> **诚实事实**：核心零第三方依赖、Python 3.8+；**118 项离线测试全绿**（含 Agent 层 11 项；公开仓库可复现，历史 31 / 89 为旧快照）；**24 题四维评测 + 6 题真实抽检**；最新 release **v0.8.0**。当前评测是**检索层小样本**，指标带样本量与口径，不外推为真实成功率或模型准确率。

**为什么值得看 30 秒**

- **可看**：[2 分钟 Agent 决策演示](assets/demo-walkthrough.webm) — 真实浏览器操作录屏，经 42 镜头快切剪辑（3 处 0.25s 转场，无空转静帧），走完「问题进入 → Agent 三选一 → 调用工具轨迹 → 答案＋依据句高亮」；纯字幕、无旁白，BGM 待补。5 个样例由离线桩驱动，页面固定标注"演示数据"，未调用真实模型、不冒充生产接口。
- **可玩**：[在线演示（免密钥）](https://examrag-demo.app.workbuddy.host/?sharecode=YTW7YFIS3R) — 提问 / 出题 / 只看检索三个标签，逐句依据联动高亮；预设问题可以直接玩出命中、拒答与模式差异。
- **可证**：[24 题评测集](examples/eval_cases.json) + [逐条运行记录](examples/eval_run_real.txt)：覆盖命中、拒答、溯源、出题，词面与 TF-IDF 两档同口径对比；这是**检索层评测**，非 Agent 评测，指标带样本量与口径，不外推为成功率。
- **可追**：[迭代日志](examples/iteration_log.md) — 4 轮改动都有 commit 与前后指标，反推的起因不冒充原始用户反馈。
- **可评审**：[作品集入口](PORTFOLIO.md) 一页速览；[PRD](PRD.md) 把用户场景、功能优先级、验收标准、指标口径与风险写成完整产品文档；[三页高保真原型（免登录在线）](https://examrag-prototype.app.workbuddy.host/?sharecode=RV44J2ZAG6) 可点击切换、可输入提问，源文件在 `prototype/index.html`。
- **可复用**：核心零第三方依赖，Python 3.8+ 直接跑；已知限制（TF-IDF 非语义、第三章缺正文等）如实写在 README 里。

> 资料说明：内置文本为学习用途整理的知识点，**不含原书扫描图**；若权利人提出异议将立即移除。

## 解决什么问题

备考时直接问大模型，答案读着通顺，却可能没有出处；翻教材核对，又要从头找是哪一段。

ExamRAG 把找资料放在本地：检索离线跑，结果看得见，只把选中的几块交给模型。提示词限定模型只用这些资料、末尾写出依据，资料里没有的就回答「资料中未提及」。

## 给招聘方：这是产品项目，不是算法 Demo

> **版本口径**：GitHub 最新 release 为 **v0.8.0**（[查看发布说明](https://github.com/huiren789/exam-rag/releases/tag/v0.8.0)），与本仓库 README 一致，均为 **v0.8.0 / 24 题四维评测 / 118 测试**（本机 2026-12-02 复跑；旧 107 / 89 / 31 均为历史快照，不与本轮相减）；旧 9 题口径只作历史基线保留。
>
> **岗位适配**：同一套检索 / 溯源 / 拒答骨架与评测方法可迁移到 **知识库问答 / Agent 效果评测 / Bad Case 归因**；三层标注（现有能力 / 可迁移做法 / 后续规划）与逐场景改法见 [MIGRATION.md](MIGRATION.md)。

- **用户与场景**：作者是教育技术专业学生，内置语料来自一页页拍摄整理的《教育测量与评价》教材，第一手痛点驱动功能取舍。已收集 4 位同学的真实试用反馈（**4 人访谈 / 2 人深度使用**，转述、定性、不写百分比）：使用最久的一位（17 天）在复习中发现本工具与生成式 AI 对同一知识点答案冲突，点溯源翻书核实后确认是 AI 有错漏，此后自发形成抽题核对习惯；另一位无指导地走出「找题 → 想考点 → 查证 → 结合题目作答」工作流，并自发用于列全知识点清单。据此把定位收敛为「不确定知识点的查证工具」；也有用户指出原文"不够精简"，明确不在当前版本范围。明细见 [`examples/user_feedback.md`](examples/user_feedback.md)。
- **产品决策**：选择「本地检索 + 逐句依据 + 明确拒答」而不是「接个大模型就完事」，因为备考用户要的是能核对，不是更流畅的措辞。
- **数据习惯**：以可复现评测集替代主观调参；每条限制均如实公开；失败用例不删。

## 30 秒换成你的课程

内置的《教育测量与评价》只是示例。要用在你自己的课程上，把复习资料按同样的格式整理成纯文本即可：

```text
【掌握·知识点名称】知识点正文，一段话说清一个概念。
【理解·另一个知识点】……
【了解·第三个知识点】……
```

三种标签（掌握 / 理解 / 了解）决定出题时的加权优先级，正文尽量一段一个概念。然后：

```bash
python -m examrag -q "你的问题" --material my.txt    # 换资料
```

也可以设 `EXAMRAG_MATERIAL=my.txt`，不必每次带参数。换资料后，检索、溯源、分层出题和 Web 界面照常用，不用改代码。资料格式细则见 [资料范围](#资料范围)。

从教材 PDF / Word 导入（可选依赖）：

```bash
pip install -e ".[import]"          # pypdf + python-docx，核心仍零依赖
python -m examrag --import 教材.pdf  # 也可用 .docx / .txt
python -m examrag --import 教材.docx --output my_draft.txt
```

导入**只生成草稿、不直接进检索**：已有【标签】的块原样保留，没有标签的段落一律标 `【了解·待标注】`。标签决定出题权重，必须按课本学习目标人工核定等级与知识点名称后再并入 `data/material.txt`；扫描版 PDF 需先 OCR。

## 主要功能

- 本地检索：按两字词出现次数匹配，标题命中加权，目录和小结类块降权。
- 语义检索：可选的 TF-IDF + 余弦相似度模式（`--semantic` / API 的 `semantic` 字段），同为纯标准库、离线可用，与词面检索互补。
- 向量检索：可选的 embedding 模式（`--vector` / API 的 `vector` 字段），首次需 `pip install -e ".[vector]"` 并下载模型；向量按原文哈希缓存，核心仍零依赖。
- 逐句依据：回答和检索结果都标出命中的原句与词面重合度，能从答案翻回具体一句资料。
- 检索评测：24 题分层评测集（命中 / 拒答 / 溯源 / 出题），另保留 9 题历史集用于复现旧指标。
- 分层出题：按【掌握】【理解】【了解】标签加权检索，优先从掌握级内容出题。
- 查询改写：检索分数偏低时，让模型提取关键词再检索一次。
- 重难点汇总：问「信度的重难点」这类问题时，让模型从标题清单里挑相关块。
- 并列概念拆分：问「信度和难度」时，拆成两段分别检索再合并结果。
- 离线演示：`--dry-run` 不调用模型，只打印检索结果和提示词，不需要密钥。
- Web 界面：一个单页演示界面，提问 / 出题 / 只看检索三个标签，展示带出处的回答；未配密钥时「只看检索」仍可用。
- 可选 HTTP API：FastAPI 提供 `/ask`、`/exam`、`/retrieve`、`/prompt`、`/health` 五个接口，带自动生成的 Swagger 文档；对外暴露时可开启令牌鉴权与每 IP 限流。
- 零第三方依赖：核心与语义检索都用 Python 标准库；Web/API、向量检索与资料导入按需安装。118 个离线测试，CI 覆盖 Python 3.8 / 3.11 / 3.13，并含 ruff 静态检查。

## 安装方法

需要 Python 3.8 或更高版本。克隆之后可以直接运行，不需要安装依赖：

```bash
git clone https://github.com/huiren789/exam-rag.git
cd exam-rag
python -m examrag
```

旧入口 `python tool.py` 也能用。

如果要真正调用模型，需要准备一个 API Key。默认接的是硅基流动，也可以用其他 OpenAI 兼容接口：

```bash
cp .env.example .env        # Windows PowerShell: Copy-Item .env.example .env
```

编辑 `.env`，把 `SILICONFLOW_API_KEY` 改成自己的密钥。也可以不建文件，直接设环境变量 `SILICONFLOW_API_KEY`。`.env` 已在 `.gitignore` 里，不会被提交。

可选：装成本地命令 `examrag`。如果 pip 报 `Cannot import 'setuptools.build_meta'`，说明当前 Python 没装 setuptools，跳过这一步即可，不影响使用。

```bash
pip install -e .
examrag --version
```

向量检索（可选）：

```bash
pip install -e ".[vector]"
python -m examrag -q "难度的定义" --vector
```

首次运行会下载 `BAAI/bge-small-zh-v1.5`，向量缓存在 `.cache/`，不会提交到仓库。

## 使用方法

交互模式：

```bash
python -m examrag
```

进入后可以直接提问，也可以输入 `出题 信度`、`信度的重难点`，输入 `退出` 结束。

单次命令：

```bash
python -m examrag -q "难度的定义"              # 问一个问题
python -m examrag --exam 信度                  # 出题
python -m examrag --topic "信度的重难点"        # 汇总重难点
python -m examrag -q "难度的定义" --dry-run     # 离线看检索结果和提示词
python -m examrag -q "效度" --top-k 5          # 取 5 块资料
python -m examrag -q "信度" --material my.txt  # 换一份资料
python -m examrag -q "信度" --semantic          # 用 TF-IDF 语义检索挑块
python -m examrag -q "信度" --vector            # 用 embedding 向量检索挑块
python -m examrag.evaluate --mode lexical      # 跑检索评测
```

| 参数 | 说明 |
| --- | --- |
| `-q`, `--question` | 单次提问，回答后退出 |
| `--exam [主题]` | 出题模式，主题可直接跟在后面 |
| `--topic` | 查询某主题的知识点或重难点 |
| `--top-k N` | 检索几块资料，默认 3；重难点汇总会适当放宽 |
| `--material PATH` | 指定资料文件 |
| `--import PATH` | 把 PDF / Word / TXT 提取成资料草稿（需 `.[import]`）；标签须人工核定 |
| `--output PATH` | 配合 `--import` 指定草稿输出路径 |
| `--dry-run` | 只显示检索结果和提示词，不联网（含 `--vector` 组合，向量改用离线桩） |
| `--semantic` | 用 TF-IDF 语义检索挑块（默认词面匹配），离线零依赖 |
| `--vector` | 用 embedding 向量检索（需安装 `.[vector]` 并下载模型） |
| `--version` | 查看版本 |

退出码：`0` 成功，`1` 配置、网络或资料错误，`130` 用户按 Ctrl+C 中断。

## Web 界面与 HTTP API（可选）

核心工具不装任何第三方库也能用。想要网页界面或接口，再装这一组依赖：

```bash
pip install -e ".[api]"
python -m examrag.web        # Web 界面：http://127.0.0.1:8000
python -m examrag.api        # 只有接口：http://127.0.0.1:8000/docs
```

也可以直接 `uvicorn examrag.api:app --reload`（根路径同样带演示页）。Web 页的「向量检索」勾选框会在服务端未安装依赖时自动禁用。`/docs` 是 FastAPI 自动生成的交互文档，可直接在页面里填参数调试。

**在线演示**：https://examrag-demo.app.workbuddy.host/?sharecode=YTW7YFIS3R （线上未配置模型密钥，提问/出题由 WorkBuddy 云服务的免密钥模型通道驱动，检索与溯源仍由本地后端保证）。

演示页现在有三枚预设问题 chip（命中与溯源 / 拒答 / 只看检索）和一枚「对比两档检索」按钮，10 秒就能玩出产品差异。下面两张是真实浏览器截图，不是终端风格示意图：

| 资料里没有时明确拒答 | 词面 vs TF-IDF 同题对比 |
| --- | --- |
| ![拒答示例](assets/demo_refusal.png) | ![检索对比示例](assets/demo_compare.png) |

五个接口：

| 方法 | 路径 | 作用 | 需要密钥 |
| --- | --- | --- | --- |
| GET | `/health` | 健康检查（版本、资料块数、密钥是否已配置，不回传密钥本身） | 否 |
| POST | `/retrieve` | 纯本地检索，返回命中的资料块、标签与掌握等级 | 否 |
| POST | `/prompt` | 返回组装好的提示词与检索结果（不调用模型），供前端直连云模型 | 否 |
| POST | `/ask` | 提问，检索后调用模型，回答注明依据 | 是 |
| POST | `/exam` | 出题，按掌握等级加权检索后让模型出题 | 是 |

请求和响应都是 JSON。例如：

```bash
curl -X POST http://127.0.0.1:8000/retrieve \
  -H "Content-Type: application/json" \
  -d '{"question": "难度的定义", "top_k": 2}'
```

```json
{
  "question": "难度的定义",
  "count": 2,
  "sources": ["掌握·难度的定义、理解·信度的定义"],
  "chunks": [
    {"tag": "掌握·难度的定义", "level": "掌握", "text": "难度是指……"}
  ]
}
```

`/ask` 的请求体是 `{"question": "...", "top_k": 3}`，响应含 `answer`、`sources`（依据块标签）和 `note`（查询改写提示）；`/exam` 的请求体是 `{"topic": "...", "top_k": 3}`，响应额外含 `levels`（检索块的掌握等级）。三个接口都接受可选的 `"semantic": true`（TF-IDF）或 `"vector": true`（embedding）来切换检索器，两者同时开启时以向量为准；响应里的 `evidence` 字段给出逐句依据。`/health` 的 `vector_available` 表示服务端是否装了向量依赖。缺密钥、资料路径错误、`top_k < 1` 都会返回 400 和中文说明。

**对外暴露前**：默认不启用鉴权，方便本地开发与公开演示页零配置访问。部署到公网时请设置 `EXAMRAG_API_TOKEN`，此后四个业务接口都要求 `Authorization: Bearer <令牌>`（或 `X-API-Key: <令牌>`）；`/health` 与 `/docs` 保持公开，便于监控和调试。设 `EXAMRAG_RATE_LIMIT=N` 可限制每个 IP 每分钟最多 N 次业务请求，非法值视为不限流。

模型密钥与访问令牌都只从环境变量或 `.env` 读取，不经过 HTTP 请求，也不会出现在响应里。四个接口的完整请求/响应示例（含真实输出与错误响应）见 `examples/api_examples.txt`。

## 输入 / 输出案例

### 提问

```bash
python -m examrag -q "难度的定义是什么"
```

```text
（检索到：掌握·难度的定义、理解·信度的定义、理解·效度的定义）

AI：难度是衡量试题难易程度的指标，通常用通过率 P 表示，P=x̄/w，P 越大越容易。
    另一种写法是 q=1−P，q 越大越难。报告难度时应说明用的是哪一种。
依据：【掌握·难度的定义】
```

检索行是程序的真实输出；AI 回答是一次生成示例，实际措辞取决于所配模型。真实调用（含完整回答与出处）见 [examples/real_run.txt](examples/real_run.txt)。

### 出题

```bash
python -m examrag --exam 信度
```

```text
（检索到：掌握·重测信度、掌握·重测信度的局限与适用、掌握·复本信度｜等级：掌握、掌握、掌握）

AI：1.（简答）重测信度的误差变异来源是什么？适用于哪类测验？
    2.（概念辨析）等值性系数和等值稳定性系数有什么区别？
    3.（列举）使用重测信度有哪些局限？
```

检索行是程序的真实输出，题目同样是生成示例。

### 离线 dry-run

```bash
python -m examrag -q "难度的定义" --dry-run
```

```text
（检索到：掌握·难度的定义、理解·信度的定义、理解·效度的定义）
（依据句：掌握·难度的定义：在报告难度时应指明是哪种难度的计算方法，由于当前国内外文献中普遍使用得分率（通过率）…（重合 3）；理解·信度的定义：信度可定义为真分数方差与实得分数方差的比率：rXX=S²T/S²X（公式4-3），也…（重合 1）；理解·效度的定义：在教育测量理论中，效度（rXY）被定义为在测验总变异中与测量目的有关的真实变异数，即…（重合 1））

--- 真实模式下将发送给模型的提示词 ---
只根据以下资料回答问题。资料里没有的，就回答「资料中未提及」。回答后注明依据了哪段资料。

资料：
【掌握·难度的定义】难度是指测验试题或测量项目的难易程度……
（此处省略其余资料块）
问题：难度的定义
--- （已跳过 API 调用，dry-run 模式）---
```

这一段是从实际运行输出里逐字摘录的，省略了过长的资料正文。更多示例在 `examples/demo_question.txt` 和 `examples/demo_exam.txt`。

dry-run 的离线承诺覆盖所有检索模式：即使组合 `--vector`，也会改用内置的离线向量桩（确定性假向量），绝不加载或下载真实 embedding 模型。真实模式下向量检索才需要安装 `pip install -e ".[vector]"`。

## 检索评测

**v2 四维评测**（当前主口径）：`examples/eval_cases.json` 含 24 题——10 命中、6 拒答、4 溯源、4 出题，标注时只看教材、不问模型。命令：

```bash
python -m examrag.evaluate --mode lexical --extended --ask offline --log examples/eval_run_offline.txt
python -m examrag.evaluate --cases examples/eval_cases_real6.json --mode lexical --extended \
  --ask real --max-tokens 128 --log examples/eval_run_real.txt
```

`--ask offline` 用确定性桩只评「检索 → 拒答判定 → 依据标注契约」链路，不调用模型、不评语言质量；`--ask real` 逐题调用真实模型。24 题真实批量曾两次遇到服务商 180 秒超时、整批失败，未按成功计；正式生成层证据采用覆盖四类的 **6 题真实抽检**（`eval_cases_real6.json`），超时情况如实写在报告里。详细指标、样本量、口径与逐条原始输出见 [评测报告](examples/eval_report.md)、[离线记录](examples/eval_run_offline.txt) 与 [真实抽检记录](examples/eval_run_real.txt)。

**v1 历史检索评测**：`examples/eval_cases_legacy9.json` 保留 9 题旧口径，命令 `python -m examrag.evaluate --cases examples/eval_cases_legacy9.json --mode lexical|semantic`，默认输出简表，`--json` 输出明细。

| 模式 | hit@1 | hit@3 | MRR |
| --- | --- | --- | --- |
| 词面（默认） | 0.889 | 1.000 | 0.926 |
| TF-IDF | 0.556 | 0.889 | 0.685 |

这些是历史样本上的回归指标，不能外推为真实成功率。指标于 2026-11-29 补齐第七章资料块后重算，此前口径为词面 0.778 / 0.889 / 0.815、TF-IDF 0.556 / 1.000 / 0.741，不可跨版本直接比较。向量模式需要先安装依赖；评测脚本本身零依赖。

## 验证与迭代

完整迭代链与本机实测记录见 [examples/iteration_log.md](examples/iteration_log.md)。迭代起因从 commit 与 `CHANGELOG.md` 反推，不冒充原始用户反馈；每轮改动都有对应 commit 可查。

此前用例「区分度怎么计算」的期望块实为难度计算方法，资料里没有独立的区分度知识块；2026-11-29 按课本第七章补齐区分度资料块并修正期望，该题现命中第 1 位。详见记录文件。

## 配置

| 配置项 | 读取顺序（高到低） | 说明 |
| --- | --- | --- |
| `SILICONFLOW_API_KEY` | 环境变量 → `.env` | 模型密钥，只在调用模型时需要 |
| `EXAMRAG_BASE_URL` | 环境变量 → `.env` → 默认硅基流动地址 | 换其他 OpenAI 兼容接口 |
| `EXAMRAG_MODEL` | 环境变量 → `.env` → `Qwen/Qwen3-8B` | 换模型 |
| `EXAMRAG_TIMEOUT` | 环境变量 → `.env` → 90 | 模型请求超时秒数，非正整数回落 90 |
| `EXAMRAG_MAX_TOKENS` | 环境变量 → `.env` → 空 | 回答 token 上限；不设置时不限制，批量评测建议 256 |
| `EXAMRAG_COURSE_NAME` | 环境变量 → `.env` → 空 | 系统提示词中的课程名；空则使用通用「课程辅导老师」 |
| `EXAMRAG_API_TOKEN` | 环境变量 → `.env` → 空 | 对外暴露时的访问令牌；空表示不启用鉴权 |
| `EXAMRAG_RATE_LIMIT` | 环境变量 → `.env` → 0 | 每 IP 每分钟业务请求上限；0 或非正整数表示不限流 |
| `EXAMRAG_MATERIAL` | 环境变量 → `.env` → `data/material.txt` | 换资料文件；相对路径按仓库根算 |
| `EXAMRAG_VECTOR_MODEL` | 环境变量 → `.env` → `BAAI/bge-small-zh-v1.5` | 换 embedding 模型 |
| `EXAMRAG_VECTOR_CACHE` | 环境变量 → `.env` → `.cache/vectors.json` | 换向量缓存位置；相对路径按仓库根算 |
| `--material` | 命令行 | 优先级最高 |

## 代码结构

```text
examrag/
  config.py      环境变量、.env、路径和常量
  models.py      资料块领域模型 Chunk：标签/等级/正文只解析一次
  retrieval.py   本地词面检索（与语义检索同契约）
  llm.py         模型调用和错误处理
  smart.py       查询改写、重难点、并列概念拆分；检索器可注入
  semantic.py    可选的 TF-IDF 语义检索（纯标准库）
  vector.py      可选的 embedding 检索与向量缓存
  evaluate.py    检索评测 CLI（旧三指标 + --extended 四维入口）
  evalgen.py     四维评测实现：确定性桩、分组指标与原始记录
  service.py     CLI、API、Web 共用的检索、提示词与结果组装
  cli.py         命令行参数和交互循环
  api.py         可选的 FastAPI HTTP 接口
  web.py         Web 演示界面入口
  static/        演示页 HTML
  ingest.py      可选：PDF / Word / TXT 资料导入（需 .[import]）
data/material.txt   内置资料，112 个带标签块 + 6 行章节标题（不参与检索）
tests/              118 个离线测试（API 测试在缺依赖时自动跳过）
examples/           示例输出、评测集与逐条运行记录（eval_report.md / eval_run_*.txt）
prototype/          三页高保真可交互原型（独立静态页，零外部资源）
PORTFOLIO.md        作品集入口：2 分钟 Agent 决策演示、证据索引与已知限制
PRD.md              产品需求文档（v1.0，对应产品 v0.8.0）
docs/adr/           架构决策记录
tool.py             旧入口
```

## 测试

```bash
python -m unittest discover -s tests -v
```

118 个测试（含本轮新增 11 个 Agent 路由测试），不需要密钥，也不需要联网。旧快照中的 75 核心 / 6 导入 / 26 API 分层数字为历史基线，不与本轮相减；API / Web 测试在装了 `fastapi`/`httpx` 时才运行，缺依赖会自动跳过（其中 8 个覆盖令牌鉴权与 IP 限流）。GitHub Actions 在 push（main 分支）和 pull request 时分三组运行：核心测试覆盖 Python 3.8 / 3.11 / 3.13，API 测试覆盖 3.11 / 3.13，另有 ruff 静态检查。

资料块在 `models.py` 里解析成 `Chunk` 对象，标签和掌握等级全链路只读字段，不再重复正则。词面、TF-IDF 与 embedding 三种检索器遵守同一个函数契约，策略层通过 `retrieve_fn` 注入检索器，所以查询改写、重难点汇总和并列概念拆分对三种模式都生效。三种检索器的分数口径不同，命中阈值分别设定，避免误触发查询改写。

## 资料范围

内置《教育测量与评价》资料 112 个带标签块 + 6 行章节标题（标题不参与检索），覆盖第一、二、四、五、六、七章的内容块和章末小结、练习，标签为【掌握 / 理解 / 了解】。第七章「项目区分度」于 2026-11-29 依课本补齐，按学习目标定标签：定义与功能为了解级，计算方法为掌握级，与难度、信度的关系为理解级。现有资料里第三章没有正文块，这里如实说明，没有补写原始资料里没有的章节。

## 已知限制

- 默认检索是词面匹配；TF-IDF 缓解措辞差异，embedding 才有同义词级的语义召回，但需要额外依赖和模型下载。
- 依据句按中文标点启发式切分，极长句或跨句表述的定位不一定准确。
- 从 PDF / Word 导入只生成待核定草稿，标签和知识点名称仍需按课本学习目标人工核定；扫描版 PDF 需要先 OCR。
- 不支持追问上下文，每个问题都独立检索。
- HTTP API 默认只监听 127.0.0.1、不启用鉴权；对外暴露须自行设置 `EXAMRAG_API_TOKEN`（建议同时设 `EXAMRAG_RATE_LIMIT`），否则任何人都能调用 `/ask` 等接口。限流是进程内按单 IP 固定窗口统计，多实例部署需改用网关或共享存储。
- 回答质量取决于所配的模型。调用链已用桩函数与本地模拟服务测过，并于 2026-11-29 用真实密钥调用硅基流动验证过三类用法（提问 / 出题 / 重难点），输出见 `examples/real_run.txt`；密钥未写入仓库。默认模型 Qwen3-8B 在本次环境 30 秒会超时，默认超时已放宽到 90 秒；若仍不稳定，可设 `EXAMRAG_TIMEOUT=180` 与 `EXAMRAG_MAX_TOKENS=256` 限制思考链长度。
- 资料如果来自不可信来源，可能存在提示词注入风险，不要把密钥放进资料文件。

## Roadmap

- [x] 关键词检索、出题、分层加权、查询改写
- [x] 单元测试、CI、环境变量配置、dry-run
- [x] 可选 HTTP API（检索 / 问答 / 出题 / 健康检查 + Swagger 文档）
- [x] Web 界面（在线演示）+ 可选 TF-IDF 语义检索
- [x] 结构重构：Chunk 领域模型、统一检索器契约、语义模式复用完整策略链
- [x] 可选 embedding 向量检索与向量缓存
- [x] 逐句依据定位与检索评测集
- [x] 24 题四维评测（命中 / 拒答 / 溯源 / 出题）与双分支运行记录
- [x] 导入 PDF / Word 资料（生成待核定草稿，非自动标注；2026-11-29）

## 架构决策

选择理由与取舍记录在 [docs/adr](docs/adr)：零依赖核心、统一检索器契约、检索策略分层、逐句依据。

## 参与贡献

开发流程、怎么加检索器、怎么改评测集见 [CONTRIBUTING](CONTRIBUTING.md)；版本历史见 [CHANGELOG](CHANGELOG.md)。

## License

[MIT](LICENSE) © 2026 huiren789
