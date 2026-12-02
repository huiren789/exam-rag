# 更新记录

所有显著变更都记录在这里。格式参考 Keep a Changelog，版本遵循语义化版本。

## [Unreleased] - 2026-12-02（演示视频快切重制）

用户反馈上一版 2 分钟视频节奏慢、画面平、BGM 糊。本轮只重做呈现层：42 镜头快切、纸感工程风格、CC0 无损 BGM 待补；功能代码与测试未改，不 push、不发布。

- `assets/demo-walkthrough.webm` 与 `docs/assets/demo-walkthrough.webm` 同名替换：120.00s / 1280×720 / 25fps / VP9，四段实拍经 3 处 0.25s xfade 拼接，首帧即结果；裁掉首次加载约 1.8s 空白前导。
- 新增 `examrag/static/agent-film.html`：纸感底 + 工程网格 + 三色决策竖轨 + 右侧案例数据面板 + 原始 JSON 打字机 + 证据链 SVG 连线 + 得分条；`window.__FILM__` 时间轴驱动，只读离线桩数据，`demo-agent.html` 未改。
- 新增 `scripts/record_agent_film.py`：`record / assemble / mix / publish` 四模式；`mix` 模式预留给 CC0 无损 WAV，参数固定为不低通、`loudnorm=I=-15:TP=-1.5:LRA=11`、Opus 192 kbps。
- BGM 当前未加入：已核实 Wikimedia Commons CC0 的 16-bit 无损 WAV 来源，但下载被本机安全策略拦截，待用户提供文件后执行 `--mode mix`；不做付费替代、不读取密钥。
- 文档同步：README / PORTFOLIO 残留的 107 测试改为本机实测 118；重新生成 `docs/index.html`，清掉"60 秒"旧口径；历史条目（含 Mixkit 旧 BGM 记录）保留不改写。

## [Unreleased] - 2026-12-02（Agent 单步决策层与 2 分钟演示）

本轮补上「程序自己决定调检索／查询／拒答」的单步路由层，并替换旧的 60 秒演示视频；不改检索算法、不发新版本标签。118 个离线测试本机复跑全绿（原 107 + 新增 11）。全程离线桩驱动，不调用真实模型、不读密钥、不写通过率。

### 新增
- `examrag/agent.py`：`Action` 三枚举、`decide()` 结构化 JSON 决策（解析失败保守回退并留痕）、`run_agent()` 组装可核对轨迹；决策与回答共用注入的 `ask_fn`，用 `DECISION_MARKER` 区分。
- `POST /agent` 接口、`create_web_app(chunks, ask_fn, embed_fn)` 注入参数、`--agent` 命令行入口。
- `examrag/static/demo-agent.html` 独立演示页与 `demo-agent-data.js`（由 `scripts/build_agent_demo_data.py` 从真实 `run_agent` 输出生成）；暴露 `window.__DEMO__` 供录屏按 beat 控制。
- `examples/agent_demo_material.txt`、`examples/agent_demo_cases.py`：5 个离线样例覆盖 retrieve / query / refuse；其中 JD 题用于演示「字节岗位原文明写不要求生产级系统经验」的资料内事实。
- `tests/test_agent.py`、`tests/helpers.py::make_agent_stub`：覆盖三分支、兜底、证据句可回溯、query/refuse 零回答调用。
- `docs/agent-demo.md`：设计思路与证据链四层说明。

### 修改
- `assets/demo-walkthrough.webm` 与 `docs/assets/demo-walkthrough.webm` 同名替换：60.24 秒 -> 2:00.01、1280×720、25fps、VP9+Opus，纯字幕＋BGM、无旁白；BGM 为 Mixkit「Curiosity」（Diego Nava，Chillout，Stock Music Free License，可商用无需署名），做了无接缝延长并压低音量。
- `README.md` / `PORTFOLIO.md` / 重新生成的 `docs/index.html`：视频口径由 60 秒改为 2 分钟 Agent 决策演示；107 测试改为 118 测试；明确当前是单步路由、非多步 Agent。

### 说明
- 单步路由只证明代码路径跑通，不证明模型分类准确率；5 个样例不外推，成片固定标注「演示数据 · 离线桩 · 未调用真实模型」。

## [Unreleased] - 2026-12-01（真实用户证据链补齐 · 表述规范复核）

本轮不改检索算法、不发新版本标签，只把 4 位真实用户的反馈从口述变成仓库里的证据链，并同步所有对外页面。代码未变，107 测试本机两次复跑全绿。

### 新增
- `examples/user_feedback.md` 从「采集模板、尚未收集」重写为四人主档：F01 小A（17 天留存完整故事、用 RAG 抓出生成式 AI 的知识点错误）、F02 小B（6 天 / 打开不到 5 次、认真否决「标 3 次」方案）、F03 小C（自发工作流、带人方式、知识清单价值）、F04 小V（「不够精简」负面反馈）。原话按本人转述记录，未修饰、未编人数比例。
- 用户分层与信任链：目标用户＝认真听课 + 有做题习惯 + 想知道课本依据；信任链＝教师明说 > 课本导学小结 > 询问同学 > 网络课程与来源不明的试卷 > 通用大模型。
- PRD 迭代规划新增「待验证（未排期）」：老师原话提取与标注、复习路径引导，来自 4 人访谈发现的「权威来源」缺口；未做、无数据、无排期。

### 修改
- `PORTFOLIO.md`：已知边界第 5 条由「外部反馈为空」改为 4 人定性访谈；第一屏加入用户用于核对生成式 AI 答案错误的真实行为证据。
- `PRD.md`：风险表与附录索引同步为已有 4 人定性访谈；迭代规划补待验证方向与排序理由。
- `README.md`：给招聘方一节加入真实用户结论。
- `examples/user_research.md`、`examples/competitor_analysis.md`：两处「反馈为空」改为指向主档。
- 公开网页 `docs/index.html`、`docs/prd.html`：门面同步，避免招聘方点开仍是旧口径。

### 说明
- 不写「用户验证通过」「覆盖率」「满意度百分比」——4 人、转述、无截图、无对照实验，只是定性信号。
- 用户「资料库被时政/常识污染、只给最大概率答案」是用户推断，不是本项目验证的技术结论。
- 因代码未改，本轮不发布新 Release；`[Unreleased]` 表示改动已合入 main 但未打版本标签。

- 表述规范复核：删除 `PORTFOLIO.md` 与公开首页的「这是什么 / 给谁看」及「简历三行与 60 秒故事」；将 `examples/user_research.md`、`examples/competitor_analysis.md` 头部改为正式陈述；清理 `docs/design-tools.html` 的口语化自证句式；`scripts/build_site.py` 不再覆盖两份独立维护的专题页。

### 文档重定位（2026-12-02，本轮，不发新标签）

本轮不改任何代码、不升版本、不发 Release，只把项目表述从「教育题目问答工具」改写为「RAG＋评测体系的 AI 应用，可迁移到知识库问答 / Agent 效果评测 / Bad Case 归因」。代码未改，107 测试本机复跑全绿；口径仍为 **107 测试 / 24 题四维评测 / 6 题真实抽检 / v0.8.0**。

- **新增**：`MIGRATION.md`（仓库根目录）——三个场景按「拿这块 / 怎么改 / 数据路径 / 边界」四段式写成可照做配方；全程用「现有能力 / 可迁移做法 / 后续规划」三层标注。
- **修改**：`README.md` 首屏标题、口号与定位地图，三场景置于打开即见的第一屏；「给招聘方」补岗位适配入口；明确当前评测为检索层小样本，非 Agent 评测。
- **修改**：`README_en.md` / `README_ja.md` / `README_ko.md` / `README_es.md` 同步新定位与现行口径（89→107 测试、9 题→24 题四维 + 6 题抽检、99→112 块、补第七章、导入 / 鉴权 / 真实 API 的过时描述修正）。
- **修改**：个人资料库两份文档——现行修订版承载新定位与三场景，12-01 旧快照加「已作废」标记但保留历史；未新建第三份项目档。
- **说明**：多步 Agent 轨迹 / 工具调用评测与 Bad Case 自动归因工具**尚未实现**，按「后续规划」标注，不写成已具备；9 题集只作历史基线，数字不跨口径混用。

## [0.8.0] - 2026-11-29（作品集呈现升级）

本版不改检索算法，集中补「可验证、可讲述、可观看」三件事，面向招聘方表达产品价值。

### 新增
- `examples/eval_baseline.md`：改造前基线快照（107 测试全绿、9 题检索指标、代金券探针结论与分支决策）。
- `examples/eval_cases.json`：评测集 9 → 24 题，覆盖命中 / 拒答 / 溯源 / 出题四类，保留旧 `expected` 字段以兼容原评测命令。
- `examrag/evalgen.py`：确定性离线桩 `stub_ask_fn`，经现有 `ask_fn` 注入点评测「检索 → 拒答 → 依据标注」链路，不调用模型。
- `examples/eval_report.md` 与逐条运行记录：24 题离线逻辑回归 + 6 题真实抽检，四维指标带样本量与口径；24 题真实批量两次遇服务商 180 秒超时，整批失败不计入成功，如实记录。
- `EXAMRAG_MAX_TOKENS` 与 `EXAMRAG_COURSE_NAME` 配置项：限制回答 token 上限以稳定批量调用；系统提示词课程名可配置，去掉写死课程名。
- `README.md` 首屏重写：定位、可玩 / 可证 / 可追 / 可复用四条证据链，以及「给招聘方」说明。
- 演示页预设问题 chip 与词面 / TF-IDF 对比开关；真实浏览器截图替换程序化示意图。

### 修复
- `SYSTEM_PROMPT` 去掉写死的课程名，改由 `EXAMRAG_COURSE_NAME` 配置；README「换资料即可用于任何课程」不再自相矛盾。
- `examples/api_examples.txt` 与 `docs/adr/ADR-0003*` 的旧版本、块数与指标口径同步到当前版本，并注明旧口径不可比。
- 资料版权与来源声明：只保留整理后的知识点文本，不含原书扫描图；权利人提出异议即移除。

### 测试与指标
- 旧命令 `python -m examrag.evaluate --mode lexical|semantic` 的输出字段与口径保持不变；新四维指标只追加字段。
- 107 个离线测试、CI 三版本矩阵与 ruff 检查保持通过。

### 作品集口径补齐（同日）
- `PRD.md`、`README.md`、`PORTFOLIO.md` 统一版本口径：GitHub 最新 release 为 v0.7.0，v0.8.0 改动已合入 main、尚未发 release 标签；对外数字统一为 24 题四维评测 / 107 测试，9 题仅作历史基线。
- `PORTFOLIO.md` 重写为一页纸入口：产品是什么 → 30 秒体验 Demo → 三页原型看哪页 → 原始数据在哪 → 已知限制三条。
- `examples/user_feedback.md` 新增：外部试用采集脚本与反馈处理表模板，明确未收集真实反馈前不写第三方结论。
- `README.md` 加作品集入口徽章与链接；`prototype/index.html` 顶部加「体验真实 Demo」跳转入口。
- 同日补发 **GitHub Release v0.8.0**（tag `v0.8.0`），README / PRD / PORTFOLIO / 简历的版本口径统一改为「最新 release v0.8.0」。
- 三页高保真原型发布为**免登录在线预览**，README / PRD / PORTFOLIO 均加入公开链接；原型内「体验真实 Demo」仍指向原有免密钥在线 Demo。

## [0.7.0] - 2026-11-29

本版补齐资料、打通导入与真实调用，并把 API 从「本地可用」推到「可对外暴露」。

### 新增
- `examples/real_run.txt`：用真实密钥调用硅基流动的四条完整输出（提问 / 出题 / 重难点 / 默认模型验证），密钥未写入仓库。
- `EXAMRAG_TIMEOUT` 配置项：模型请求超时可用环境变量或 `.env` 覆盖。
- HTTP API 可选防护：`EXAMRAG_API_TOKEN` 令牌鉴权（支持 Bearer / X-API-Key）与 `EXAMRAG_RATE_LIMIT` 每 IP 每分钟限流；默认关闭，`/health` 与 `/docs` 保持公开。`/health` 新增 `auth_enabled` 与 `rate_limit_per_minute` 两个状态字段，不回传令牌值。
- 依课本第七章补齐项目区分度资料块：17 个块（定义、功能、与难度/信度关系、分组/不分组计算法、评价三分支、小结与练习），按学习目标定标签；资料带标签块 95 → 112。
- 资料导入 `--import`：`examrag/ingest.py` 支持 PDF / Word / TXT，按需安装 `.[import]`；只生成待核定草稿，`【了解·待标注】` 不自动判等级，不覆盖原资料。
- `examples/iteration_log.md`：迭代链（前八轮标注从 commit 反推）与本机实测、真实反馈分开记录。

### 修复
- 模型请求默认超时 30 → 90 秒：实测默认模型 Qwen3-8B 在 30 秒超时，放宽后跑通；非法超时值回落默认。
- README 删除「没有用真实密钥调用商业服务」的过时限制，改为指向真实调用记录。
- README 删除「目前不能直接导入 PDF / Word」的过时限制，改为准确边界（草稿需人工核定、扫描版需 OCR）。
- 评测用例「区分度怎么计算」期望块标错（期望的是难度计算方法）：修正期望并补齐资料后，该题从第 − 位变为第 1 位。
- README 虚假表述「11 位同学体验使用」此前已改为第一用户口径，本次同步块数与评测指标口径。
- v0.1.0 / v0.2.0 / v0.3.0 三个历史 Release 正文中的「11 位同学体验使用」已更正为第一用户口径，并标注更正日期。

### 测试与指标
- 测试 89 → 95（新增 6 个导入测试，用 TXT 走通、不需额外依赖）；随后真实调用修复增加到 97（2 个超时配置测试），API 防护收口增加到 107（8 个接口层鉴权/限流测试 + 2 个配置层测试）。
- 检索评测（9 题，历史样本）词面 hit@1 0.778 → 0.889、hit@3 0.889 → 1.000、MRR 0.815 → 0.926；TF-IDF hit@3 1.000 → 0.889、MRR 0.741 → 0.685。口径已变，不与旧版直接比较。

## [0.6.0] - 2026-11-22

### 新增
- 接入 WorkBuddy 云服务，在线演示免密钥提问 / 出题：后端新增 `POST /prompt` 接口，只做检索与提示词组装、不调用模型；演示页前端经云 SDK 直连云端大模型流式作答，访客无需配置任何 API 密钥，检索与溯源仍由本地后端保证。
- 演示页暗色模式：颜色全量变量化，跟随系统并支持手动切换（localStorage 记忆，首帧前定主题防白闪）。
- 溯源联动高亮：依据句与资料块双向点击定位（滚动 + 脉冲高亮）。
- 检索历史：记录最近 10 条（提问 / 出题 / 检索），点击回填自动提交，支持清空。

### 修复
- 云 SDK 从 jsdelivr CDN 改为项目内嵌本地加载（`examrag/static/workbuddy-cloud-sdk.js`）：jsdelivr 在部分国内网络不可达，会导致云功能初始化失败；内嵌后页面无第三方 CDN 依赖。

## [0.5.2] - 2026-11-22

### 修复
- API 错误响应不再可能泄露本机绝对路径：`/health` 的 `material_error` 与三个 POST 端点的资料缺失错误统一为不含文件系统痕迹的固定文案。
- `--dry-run --vector` 现在真正离线：改用内置的确定性离线向量桩，绝不加载或下载真实 embedding 模型；缺依赖的友好提示保留给真实模式。
- CLI `-q` 输出示例补上「依据句」行，`examples/demo_question.txt`、`examples/demo_exam.txt` 与 README 示例均逐字取自真实运行输出。

### 重构（无行为变化）
- bigram 计数与客套词剥离收敛到 `models.bigrams` / `models.strip_fillers` 单一实现，词面 / TF-IDF / 证据句三处共用同一口径；`retrieval.bigrams` / `retrieval.clean` 保留为兼容名。评测指标前后完全一致（hit@1 0.778 / hit@3 0.889 / MRR 0.815）。
- 「整门课」触发词收进 `config.COURSE_SCOPE_KEYS`，与 `FOCUS_KEYS` 同一处维护。
- 测试共享夹具 `tests/helpers.py`：资料块样本、ask 桩、向量桩三处重复定义收敛到一个文件。
- 测试不再硬编码版本号与资料块数（改为读 `config.VERSION` 与范围断言）。

### 工程化
- CI：push 限定 main 分支、并发去重、job 超时、pip 缓存、actions 固定到 commit SHA，新增 ruff 静态检查 job（宽松规则集）。
- 演示页无障碍：tab 补 `role` / `aria-selected` 与方向键切换、结果区 `aria-live`、`alert()` 改内联提示、处理 FastAPI 422 数组型 detail、动态数值统一转义。
- 端口解析兜底：`web.py` 非法 PORT 回落默认值；`python -m examrag.api` 支持 `EXAMRAG_API_PORT`。
- `.env.example` 补 `EXAMRAG_VECTOR_MODEL` / `EXAMRAG_VECTOR_CACHE`；移除已过时的 `UPLOAD.md`；pyproject 简介去掉营销句。

### 测试
- 测试 82 → 85；新增 API 路径泄露回归、dry-run 向量离线性（问答与出题）用例。

## [0.5.1] - 2026-11-22

### 新增
- `EXAMRAG_VECTOR_MODEL` / `EXAMRAG_VECTOR_CACHE` 环境变量，可覆盖 embedding 模型与向量缓存路径。
- `CONTRIBUTING.md`、`CHANGELOG.md`。
- 打包元数据：keywords、classifiers、项目链接。

### 测试
- 测试 78 → 82；新增向量模型/缓存配置、API 向量问答与出题、CLI 缺依赖提示的覆盖。

## [0.5.0] - 2026-11-21

### 新增
- 可选 embedding 向量检索：`--vector` / API `vector` 字段，与词面、TF-IDF 共用同一检索器契约；核心仍零依赖。
- 向量缓存：按「模型名 + 原文」哈希缓存到 `.cache/vectors.json`，不入库。
- 逐句依据：结构化结果新增 `evidence` 字段，标出命中原句与词面重合度；CLI / API / Web 三端展示。
- 检索评测：`examples/eval_cases.json` 与 `python -m examrag.evaluate`，输出 hit@1 / hit@3 / MRR。
- 架构决策记录：`docs/adr` 四篇。

### 测试
- 测试 62 → 78；向量、评测与依据句均有覆盖，向量测试用注入桩不下载模型。

## [0.4.0] - 2026-11-21

### 重构
- 新增 `Chunk` 领域模型，标签 / 掌握等级 / 正文只解析一次，替换原先散落在 6 处的重复正则。
- 词面与 TF-IDF 检索统一为同一函数契约；策略层通过 `retrieve_fn` 注入检索器。
- API 的 `/ask`、`/exam` 复用 `service` 层，CLI 与 Web/API 不再各写一套组装逻辑。

### 修复
- 语义模式绕过查询改写 / 重难点 / 并列拆分策略的问题；三种检索器分别设命中阈值。
- `--top-k` 在问答策略层未透传的问题。
- 导航块在语义检索中同样降权，排序口径与词面一致。

## [0.3.0] - 2026-11-21

### 新增
- Web 演示界面与在线预览。
- 可选 TF-IDF 语义检索（`--semantic` / API `semantic` 字段），纯标准库。
- `examples/api_examples.txt` API 示例。

## [0.2.0] - 2026-11-21

### 新增
- 可选 FastAPI HTTP 层：`/health`、`/retrieve`、`/ask`、`/exam`，带自动 Swagger 文档。
- `service` 共用业务层，CLI 与 API 共享检索与提示词组装。

## [0.1.0] - 2026-11-20

### 新增
- 首个可用版本：本地词面检索、可溯源回答、分层出题、查询改写、`--dry-run` 离线演示、环境变量密钥管理。
