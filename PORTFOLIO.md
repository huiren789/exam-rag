# ExamRAG 作品集入口（招聘方 60 秒速览）

> 面向 AI 产品经理 / 产品运营岗位。**先结论，再证据，最后限制**。所有数字以 [`examples/eval_report.md`](examples/eval_report.md) 为准，全部带样本量、不外推为成功率。
>
> **版本口径**：GitHub 最新 release 为 **v0.8.0**（[发布说明](https://github.com/huiren789/exam-rag/releases/tag/v0.8.0)），与本文、PRD、简历一致，均为 **v0.8.0 / 24 题四维评测 / 107 测试**。

---

## 1. 产品是什么（30 秒）

**课程复习时，每个答案都能翻回教材原文核对。**

备考时直接问大模型，答案很顺但没有出处；翻教材核对，又不知道是哪一段。ExamRAG 把「找资料」和「生成答案」拆开：检索在本地跑、结果看得见，只把选中的少数片段交给模型；模型被限定只依据这些片段作答，资料里没有就明确说「资料中未提及」。

- 核心零第三方依赖，Python 3.8+ 直接跑；三档检索（词面 / TF-IDF / 向量）走同一套契约。
- 答案逐句可溯源；点击依据句高亮对应原文；问题覆盖不了时明确拒答、不编造。
- 内置语料来自作者逐页拍摄整理的《教育测量与评价》，只保留结构化文本、不含原书扫描图。

---

## 2. 30 秒怎么体验在线 Demo

打开 **[在线演示（免密钥）](https://examrag-demo.app.workbuddy.host/?sharecode=YTW7YFIS3R)**，不用注册、不用填 API Key。按这个顺序点，30 秒能看到三个核心决策：

| 步骤 | 点哪里 | 你会看到什么 |
| --- | --- | --- |
| 1 | 首页预设问题「试一试：看命中与溯源」 | 答案 + 依据标签 + 依据句，点依据句高亮原文 |
| 2 | 预设问题「试一试：看拒答」 | 明确回答「资料中未提及」，而不是编一个听起来合理的答案 |
| 3 | 「对比两档检索」按钮 | 同一问题在词面与 TF-IDF 下结果不同，可当场核对 |

---

## 3. 三页原型看哪页

**[界面原型 · 免登录在线预览](https://examrag-prototype.app.workbuddy.host/?sharecode=RV44J2ZAG6)**（源文件 [`prototype/index.html`](prototype/index.html)）是**可点击切换、可输入提问**的高保真原型，不是静态图；招聘方点开即看，无需登录。

| 页面 | 重点看什么 | 对应截图 |
| --- | --- | --- |
| 首页 | 3 秒定位：大标题 + 一个焦点提问框 + 三张能力卡 | [`proto_home.png`](assets/proto_home.png) |
| 提问页 | 输入问题 → 骨架屏 → 结果 / 拒答两路；四档切换里的对比双列 | [`proto_ask.png`](assets/proto_ask.png) |
| 溯源页 | 左「回答句」右「原文句」，点击联动高亮并滚动定位 | [`proto_trace.png`](assets/proto_trace.png) |

原型顶部右侧有「体验真实 Demo ↗」入口，可直接跳到免登录在线 Demo，打通「看到 → 试到」；原型本身优先探测本机 `http://localhost:8000` 的真实接口，服务不可用时用预置数据，卡片上明确标「演示数据」。

---

## 4. 107 测试与 24 题评测的原始数据在哪

| 主张 | 原文件 | 怎么复现 |
| --- | --- | --- |
| 107 个离线测试全绿 | [`tests/`](tests/)、[`.github/workflows/tests.yml`](.github/workflows/tests.yml) | `python -m unittest discover -s tests -q` |
| 24 题四维评测集（命中 10 / 拒答 6 / 溯源 4 / 出题 4） | [`examples/eval_cases.json`](examples/eval_cases.json) | 标注只看教材、不问模型 |
| 24 题离线逻辑回归原始数据 | [`examples/eval_run_offline.txt`](examples/eval_run_offline.txt) | `python -m examrag.evaluate --mode lexical --extended --ask offline --log examples/eval_run_offline.txt` |
| 6 题真实模型抽检原始数据 | [`examples/eval_cases_real6.json`](examples/eval_cases_real6.json)、[`examples/eval_run_real.txt`](examples/eval_run_real.txt) | `--cases examples/eval_cases_real6.json --ask real --max-tokens 128` |
| 指标口径、样本量与失败记录 | [`examples/eval_report.md`](examples/eval_report.md) | 24 题真实批量两次超时已如实记录，未冒充成功 |
| 9 题历史基线（旧口径，不可与上表相减） | [`examples/eval_cases_legacy9.json`](examples/eval_cases_legacy9.json) | `python -m examrag.evaluate --cases examples/eval_cases_legacy9.json --mode lexical` |
| 4 轮迭代与前后指标 | [`examples/iteration_log.md`](examples/iteration_log.md)、[`CHANGELOG.md`](CHANGELOG.md) | 迭代起因从 commit 反推，不冒充原始用户反馈 |

**主口径数字**（均带样本量，详见评测报告）：hit@1 0.900（10）、hit@3 1.000（10）、MRR 0.933（10）、拒答准确率 1.000（6）、误拒率 0.000（18）。真实抽检只有 6 题、其中拒答仅 1 题，**不能据此宣称能力可靠**。

---

## 5. 已知限制三条（问到就大方说）

1. **检索不是真语义**：默认词面匹配；TF-IDF 是字符 bigram，不是同义词级语义；向量模式需额外依赖与模型下载。
2. **拒答是流程约束，不是独立分类器**：靠提示词限定 + 评测集中的拒答统计；不支持多轮上下文，导入只生成待人工核定的草稿，教材第三章缺正文。
3. **证据样本小、口径不可混用**：评测为自制小样本，不能外推为真实成功率；24 题真实批量两次超时，正式生成层证据只有 6 题抽检（拒答 1 题）；外部用户验证目前只有作者本人，`examples/user_feedback.md` 为真实反馈预留了采集模板，未收集前不写第三方结论。

---

## 附：简历三行与 60 秒故事

**简历三行**

1. 独立设计并交付 ExamRAG：把「大模型会胡编」变成「每句话可核对」的备考 RAG 产品，核心零依赖、离线可跑、三档检索可切换。
2. 用 24 题分层评测集（命中 / 拒答 / 溯源 / 出题）替代拍脑袋调参，公开迭代日志与前后指标，把产品判断建立在可复现数据上。
3. 以真实教材语料与第一用户反馈驱动迭代，用 PRD / 原型 / 评测报告 / 在线 Demo 完成面向招聘方的产品表达。

**面试 60 秒故事**

我在备考《教育测量与评价》时发现一个矛盾：大模型回答很顺，但我没法确认它说的是不是教材原话。所以我做了 ExamRAG——把检索放在本地，答案只依据检索到的教材段落，末尾标出依据块，资料里没有就明确说未提及。关键是我没凭感觉调提示词：我建了一个 24 题的评测集，覆盖命中、拒答、溯源和出题，每一轮改动都跑一遍并留日志。过程中我也做了取舍：TF-IDF 用的是字符 bigram 不是真语义；教材第三章我手上没有正文就如实标注缺失；PDF 导入只出待核定草稿，不自动进检索。这个项目让我确认自己喜欢的是「定义用户痛点—用数据验证取舍—把结论讲清楚」这条链，也就是产品经理的工作方式。
