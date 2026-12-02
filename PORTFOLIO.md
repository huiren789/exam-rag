# ExamRAG · 作品集首页

ExamRAG 是一套 **RAG ＋ 评测体系的 AI 应用**：本地检索、逐句溯源、无依据拒答，配可复现的四维评测。同一套骨架可迁移到 **知识库问答 / Agent 效果评测 / Bad Case 归因**——从课程问答起步，能力不绑定单一学科。本作品集按「结论 → 证据 → 边界」呈现，完整源码、评测集与逐条运行记录均公开可核对。

---

## 公开材料入口（无需登录）

| 材料 | 证明什么 | 公开链接 |
| --- | --- | --- |
| **作品集首页**（本页） | 定位、成品与可核查证据 | [打开首页](https://huiren789.github.io/exam-rag/) |
| **Studio 互动演示**（推荐先看） | 三场景可点页面：课程复习／工具调用轨迹／评测看板，含构建回放与两段录屏 | [打开 Studio](https://huiren789.github.io/exam-rag/studio/) |
| **PRD 产品需求文档** | 问题、非目标、功能优先级、验收标准、风险边界 | [打开 PRD](https://huiren789.github.io/exam-rag/prd.html) |
| **四维评测报告** | 24 题离线 + 6 题抽检，数字带样本量，失败记录公开 | [打开评测报告](https://huiren789.github.io/exam-rag/eval-report.html) |
| **评测体系解读 Demo** | 四维指标 + 三项复算 + 失败留档，可点可核查 | [打开 Demo](https://huiren789.github.io/exam-rag/agent-eval.html) · [下载报告 PDF](https://huiren789.github.io/exam-rag/assets/agent-eval-report.pdf) |
| **用户调研证据** | 家教经历里提炼的诊断方法，及如何迁移成产品判断 | [打开用户调研](https://huiren789.github.io/exam-rag/user-research.html) |
| **竞品分析** | 五维框架对照同类产品，核心差异点与可迁移性 | [打开竞品分析](https://huiren789.github.io/exam-rag/competitor-analysis.html) |
| **工具能力证据** | Figma 三页高保真交互演示与 Xmind 三层功能脑图，含可下载源文件与逐条核验清单 | [打开证据页](https://huiren789.github.io/exam-rag/design-tools.html) |
| **AI 工具使用说明** | 本人使用过 Claude Code；Studio 主体由 WorkBuddy 内置 AI 会话辅助完成、人工校准口径，并非由 Claude Code 生成；会话记录面试可提供 | 见下方「核心信息」与 Studio 页构建过程 |
| **可交互原型** | 三页高保真原型，能提问、看依据、看拒答 | [打开原型](https://huiren789.github.io/exam-rag/prototype/) |
| **2 分钟 Agent 决策演示** | 问题 → Agent 判断 → 调用工具 → 答案＋溯源，纯字幕＋背景音乐 | [打开视频](https://huiren789.github.io/exam-rag/assets/demo-walkthrough.webm) |

> 以上均为独立公开网页（GitHub Pages），无需登录、不依赖任何第三方平台，可直接转发给招聘方；本页下方链接指向 GitHub 仓库的源码与原始证据存档。

---

## 核心信息：定位、成品与证据

**产品定位**：RAG ＋ 评测体系的 AI 应用——可核对的检索问答骨架，配可复现评测；从课程问答长出来，可迁移到知识库问答 / Agent 效果评测 / Bad Case 归因。

**在线演示（免密钥、免登录）**：[打开 Demo](https://examrag-demo.app.workbuddy.host/?sharecode=YTW7YFIS3R) · [三页界面原型](https://huiren789.github.io/exam-rag/prototype/) · [评测体系解读 Demo](https://huiren789.github.io/exam-rag/agent-eval.html) · [评测体系报告 PDF](https://huiren789.github.io/exam-rag/assets/agent-eval-report.pdf) · [▶ 2 分钟 Agent 决策演示（42 镜头快切 · 离线桩 · 含背景音乐）](https://huiren789.github.io/exam-rag/assets/demo-walkthrough.webm)

**真实用户证据**——另一位同学用 17 天后，在复习中发现本工具与生成式 AI 对同一知识点的答案冲突，点溯源翻到第几章、翻书核实后确认是 AI 有错漏，此后自发形成抽题核对习惯。该行为表明用户将其用于识别生成式 AI 的答案错误；详见 [`examples/user_feedback.md`](examples/user_feedback.md)（4 人访谈 / 2 人深度使用，定性非统计）。

**评测报告摘要**——以具体样本集验证产品判断，并公开失败记录：

| 维度 | 24 题离线确定性评测（主口径） | 6 题真实抽检 |
| --- | --- | --- |
| 命中 hit@1 | 0.900（10） | 1.000（2） |
| 命中 hit@3 | 1.000（10） | 1.000（2） |
| MRR | 0.933（10） | 1.000（2） |
| 拒答准确率 | 1.000（6） | 1.000（1） |
| 误拒率 | 0.000（18） | 0.000（5） |
| 依据块正确率† | 1.000（4） | 1.000（1） |
| 依据句关键词命中† | 1.000（4） | 1.000（1） |
| 取材 top3 含掌握级† | 1.000（4） | 1.000（2） |

**样本量与口径**：真实抽检 6 题、其中拒答仅 1 题；† 三项契约类指标区分度有限，不作能力证据。逐项自检、对照实验与失败留档见 [评测体系页](https://huiren789.github.io/exam-rag/agent-eval.html)，原始输出逐条公开于 [`examples/eval_report.md`](examples/eval_report.md)。

> **设计思路**：这套「检索溯源 + 无依据拒答」的设计可供需要答案可核查的场景参考，尚未完成跨场景验证。

---

## 一条叙事：从用户洞察到可评审的成品

**用户洞察** → 我在一对一家教里发现，学生说不清自己哪里不会；先让他做题定位，才发现真问题是基础断层。详见 [`examples/user_research.md`](examples/user_research.md)。

**痛点** → 把这个方法挪到 AI 应用上，真问题变成：答案很顺，但没法确认它说的是不是原文。

**产品判断** → 检索在本地跑、结果看得见；只把选中的少数片段交给模型；模型被限定只依据这些片段作答，资料没有就明确说「资料中未提及」。

**功能定义** → 三档检索（词面 / TF-IDF / 向量）走同一契约；答案逐句高亮翻回原文；资料外问题走拒答；三页高保真原型可点可问。详见 [`PRD.md`](PRD.md)、[`prototype/index.html`](prototype/index.html)。

**评测验证** → 24 题四维评测集 + 6 题真实抽检，标注先于生成、不用模型给模型打分、失败用例不删、所有数字带样本量。详见 [`examples/eval_report.md`](examples/eval_report.md)。

**竞品坐标** → 与 NotebookLM、秘塔文档层、通用大模型对照，核心差异在溯源粒度；结论是「让 AI 答案可核查」是通用质量问题，不是某个行业特有。详见 [`examples/competitor_analysis.md`](examples/competitor_analysis.md)。

---

## 六件交付物：每件证明什么

| # | 交付物 | 证明什么 |
| --- | --- | --- |
| 1 | [`examples/user_research.md`](examples/user_research.md) | **用户理解**：我从家教经历里提炼出「先诊断真问题、再按优先级给最小可验证方案」的方法，以及它如何迁移成产品判断 |
| 2 | [`examples/competitor_analysis.md`](examples/competitor_analysis.md) | **产品判断**：我对照过同类产品的取舍，知道自己的差异点在哪、能不能迁移到别的业务 |
| 3 | [`prototype/index.html`](prototype/index.html) · [在线预览](https://huiren789.github.io/exam-rag/prototype/) | **方案表达**：三页可交互高保真原型，能输入、能看到出处、能看到拒答 |
| 4 | [`examples/eval_report.md`](examples/eval_report.md) | **数据意识**：用具体样本集上的具体指标验证取舍，公开失败记录与口径边界 |
| 5 | [`PRD.md`](PRD.md) | **推进能力**：把问题、非目标、功能优先级、验收标准、风险边界写成可评审的完整文档 |
| 6 | [`docs/agent-eval.html`](agent-eval.html) · [在线打开](https://huiren789.github.io/exam-rag/agent-eval.html) · [报告 PDF](https://huiren789.github.io/exam-rag/assets/agent-eval-report.pdf) | **方法可迁移**：把评测口径做成可交互解读，公开复算过程与失败记录 |

**支撑事实**：GitHub 最新 release 为 **v0.8.0**（[发布说明](https://github.com/huiren789/exam-rag/releases/tag/v0.8.0)）；112 个带标签资料块 + 6 行章节标题；118 个离线测试全绿（[`tests/`](tests/) · [CI](.github/workflows/tests.yml)，`python -m unittest discover -s tests -q`）；4 轮迭代日志见 [`examples/iteration_log.md`](examples/iteration_log.md)。

---

## 在线 Demo 体验路径

演示入口：[2 分钟 Agent 决策演示](assets/demo-walkthrough.webm)（浏览器操作录屏，纯字幕＋背景音乐）；[在线演示](https://examrag-demo.app.workbuddy.host/?sharecode=YTW7YFIS3R)（无需注册或 API Key）。视频按以下顺序展示四步，可观察三条分支：

| 步骤 | 画面 | 观察要点 |
| --- | --- | --- |
| 1 | 问题进入 | 样例问题与固定角标「演示数据 · 离线桩 · 未调用真实模型」 |
| 2 | Agent 判断 | 三选一决策卡（retrieve / query / refuse）＋ 一句理由 ＋ 可展开的原始决策 JSON |
| 3 | 调用工具 | 逐步点亮的轨迹节点；`query` 分支明确标注「本地查询，不调用模型」 |
| 4 | 答案＋溯源 | 答案、依据标签与依据句；点依据句会高亮对应原文块 |

---

## 已知边界

1. **原型未接真实接口，默认演示数据**：原型优先探测本机 `http://localhost:8000` 的真实接口，服务不可用时用预置数据并明确标「演示数据」；跨域部署形态下接口不可达，卡片上不会冒充真实运行结果。本地同源启动才能走真实接口。
2. **样本量与口径**：24 题离线确定性评测与 6 题真实抽检是两套口径，不可相减；9 题历史基线更早，不可比。指标均带样本量与口径，见评测报告。
3. **检索不是真语义**：默认词面匹配；TF-IDF 是字符 bigram，不是同义词级语义；向量模式需额外依赖与模型下载。
4. **拒答是流程约束，不是独立分类器**：靠提示词限定 + 评测集中的拒答统计；不支持多轮上下文，PDF 导入只生成待人工核定的草稿，教材第三章缺正文。
5. **无商业用户、外部反馈为 4 人小规模定性访谈**：内置语料来自作者逐页拍摄整理的《教育测量与评价》，只保留结构化文本、不含原书扫描图。已收集 4 位同学的真实试用反馈（转述、无截图、无对照实验），其中 2 位形成深度使用：一位用 17 天，曾在复习中发现本工具与生成式 AI 对同一知识点答案冲突、点溯源翻书核实后确认 AI 有错漏，此后自发形成抽题核对习惯；另一位无人指导地走出「找题 → 想考点 → 回想知识点 → 不全时查证 → 结合题目作答」工作流，并自发用于列全知识点清单。另有 1 位使用 6 天、打开不到 5 次（未形成持续使用），1 位指出原文输出"不够精简"。这是定性访谈而非统计验证，不写百分比；详见 [`examples/user_feedback.md`](examples/user_feedback.md)。
6. **用户调研材料为定性访谈**：4 人到访为口述转述，无当时留档或对照实验；原始记录见 [`examples/user_feedback.md`](examples/user_feedback.md)。
7. **Demo 视频**：浏览器操作录屏，纯字幕＋背景音乐、无旁白，1280×720 / 25fps / VP9 视频流 + Opus 192 kbps 音轨。决策与回答均由离线桩产生，页面角标固定标注「演示数据 · 离线桩 · 未调用真实模型」，不作为真实接口运行结果呈现。
8. **Agent 是单步路由，不是多步自主 Agent**：只决定一次 `retrieve` / `query` / `refuse` 并调用一个工具；5 个样例覆盖三分支，桩只证明路由代码路径跑通，不证明模型分类准确率，也不外推为成功率。设计思路、工具映射与证据链四层见 [docs/agent-demo.md](docs/agent-demo.md)。
