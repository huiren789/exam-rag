# ExamRAG 作品集入口（简历 / 面试用）

> 面向 AI 产品经理 / 产品运营岗位的一页说明。所有数字随评测报告更新，最终以 `examples/eval_report.md` 为准。

## 简历三行

1. 独立设计并交付 ExamRAG：把「大模型会胡编」变成「每句话可核对」的备考 RAG 产品，核心零依赖、离线可跑、三档检索可切换。
2. 用 24 题分层评测集（命中 / 拒答 / 溯源 / 出题）替代拍脑袋调参，公开迭代日志与前后指标，把产品判断建立在可复现数据上。
3. 以真实教材语料与第一用户反馈驱动迭代，用 README / 在线 Demo / 评测报告完成面向招聘方的产品表达。

## 面试 60 秒故事

我在备考《教育测量与评价》时发现一个矛盾：大模型回答很顺，但我没法确认它说的是不是教材原话。所以我做了 ExamRAG——把检索放在本地，答案只依据检索到的教材段落，末尾标出依据块，资料里没有就明确说未提及。关键是我没凭感觉调提示词：我建了一个 24 题的评测集，覆盖命中、拒答、溯源和出题，每一轮改动都跑一遍并留日志。过程中我也做了取舍：TF-IDF 用的是字符 bigram 不是真语义；教材第三章我手上没有正文就如实标注缺失；PDF 导入只出待核定草稿，不自动进检索。这个项目让我确认自己喜欢的是「定义用户痛点—用数据验证取舍—把结论讲清楚」这条链，也就是产品经理的工作方式。

## 证据索引（面试时可当场打开）

| 主张 | 证据文件 |
| --- | --- |
| 能跑 / 免密钥可玩 | [在线演示](https://examrag-demo.app.workbuddy.host/?sharecode=YTW7YFIS3R)、`examrag/static/index.html` |
| 三档检索真实实现且同契约 | `examrag/retrieval.py`、`examrag/semantic.py`、`examrag/vector.py`、`docs/adr/0002*` |
| 逐句依据可翻回原文 | `examrag/models.py: evidence_sentences()`、`examrag/service.py: evidence_for_question()` |
| 24 题四维评测与原始输出 | `examples/eval_cases.json`、`examples/eval_report.md`、`examples/eval_run_offline.txt` |
| 6 题真实模型抽检 | `examples/eval_cases_real6.json`、`examples/eval_run_real.txt`（24 题真实批量超时已如实记录，未冒充成功） |
| 迭代过程可追 | `examples/iteration_log.md`、`CHANGELOG.md`、Git commit 历史 |
| 工程质量 | `tests/`（107 个离线测试）、`.github/workflows/tests.yml`、4 篇 ADR |
| 真实模型调用记录 | `examples/real_run.txt` |

## 已知限制（不要回避，面试官问到就大方说）

- 默认词面检索；TF-IDF 是字符 bigram，不是同义词级语义；向量模式需额外依赖与模型下载。
- 「资料中未提及」是提示词约束 + 评测集中的拒答统计，不是独立分类器。
- 不支持多轮上下文；导入只生成待核定草稿；第三章缺正文。
- 评测是自制小样本，指标不能外推为真实成功率；不同口径不可跨版本比较。24 题真实批量调用曾两次超时，正式生成层证据只有 6 题抽检（其中拒答 1 题）。
