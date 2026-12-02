# ExamRAG Agent 决策演示：设计思路与证据链

> 一句话结论：ExamRAG 在检索溯源能力之上提供**单步路由**：由程序在「综合检索 / 原文查询 / 资料外拒答」中三选一；5 个样例覆盖三条分支，2 分钟演示展示从问题到可核查证据的完整链路。这是单步路由，不是多步自主 Agent。

## 1. 三分支定义与判定口径

| 动作 | 什么时候选 | 工具行为 | 结果 |
| --- | --- | --- | --- |
| `retrieve` | 需要综合多块资料、组织答案并注明依据 | 综合检索：检索上下文 → 组织答案 → 标注证据句 | 答案＋依据句＋原文块 |
| `query` | 只需直接取一个明确定义、公式或原句 | 原文查询：本地检索并摘录原句 | 原句＋来源标签 |
| `refuse` | 明显超出资料范围（实时信息、课程外事实、主观建议） | 不调用工具 | 空证据，明确说明未覆盖 |

判定提示词在 `examrag/agent.py` 的 `DECISION_PROMPT`，只给资料标签目录，不塞全文；输出固定 JSON：

```json
{"action": "retrieve|query|refuse", "reason": "一句中文理由"}
```

**为什么「查询工具」映射到 `retrieve_only()` 而不是 `/prompt`**：`/prompt` 只负责组装提示词、本身不产出答案，且与综合检索职责重叠；`retrieve_only()` 直接返回可核对的原文句与标签，与综合检索形成清晰分工。

## 2. 失败兜底

决策输出解析失败、字段缺失、枚举非法或 `ask_fn` 抛异常时，统一保守回退到 `retrieve`，并在轨迹中保留原始输出与异常说明，便于逐条核对。

## 3. 证据链四层

1. **问题**：原始问题文本与样例编号，页面展示动作与依据条数。
2. **决策依据**：动作与一句中文理由，保留完整输出字段以供核对。
3. **工具轨迹**：依次记录决策、路由、上下文准备与证据标注，演示中逐步呈现。
4. **依据句可回溯**：`evidence[].sentence` 必须能在 `chunks[].text` 中找到；`tests/test_agent.py` 对每条证据句做包含断言，页面点击依据句会高亮对应原文块。

`refuse` 分支的 `sources / chunks / evidence` 全部为空，这是硬边界，测试直接断言。

## 4. 5 个离线样例

| 编号 | 问题 | 期望动作 | 看什么 |
| --- | --- | --- | --- |
| c1 | 重测信度和复本信度分别适用于什么场景？ | `retrieve` | 多块综合 + 依据句可回溯 |
| c2 | 岗位 JD 里对生产级系统经验是怎么写的？ | `query` | 资料内原句「不要求生产级系统经验」，不生成 |
| c3 | 这门课期末考试的报名截止日期是哪天？ | `refuse` | 资料外问题，空证据、不编造 |
| c4 | 信度和效度有什么关系？ | `retrieve` | 第二条检索证据 |
| c5 | 教材里难度通常用哪个符号表示？ | `query` | 第二条本地查询证据 |

演示资料 `examples/agent_demo_material.txt` 中，岗位要求块明确标注为求职清单转述，另外 4 块逐字摘自 `data/material.txt`。

## 5. 离线复现（无需密钥与联网）

```bash
git clone https://github.com/huiren789/exam-rag.git && cd exam-rag
python -m unittest discover -s tests -v
python scripts/build_agent_demo_data.py
python -m examrag --agent --dry-run -q "重测信度是什么"
```

浏览器演示页：`examrag/static/demo-agent.html` 可直接用 `file://` 打开（走预生成数据）；也可 `python -m examrag.web` 后访问 `/static/demo-agent.html`（走真实 `/agent` 接口）。两种方式都不读取 `.env` 密钥。

演示页面见 `examrag/static/agent-film.html`，数据脚本见 `scripts/build_agent_demo_data.py`，录制脚本见 `scripts/record_agent_film.py`。

## 6. 视频规格

成片 120 秒，1280×720 / 25fps，VP9 视频流 + Opus 192 kbps 音轨，纯字幕配背景音乐、无旁白。

## 7. 范围与口径

- 这是**单步路由**：一次提问只做一次决策、只调一个工具；`smart.py` 里的关键词分支属于检索策略，不计入 Agent 分支。
- 样例只证明**路由代码路径跑通**，不证明模型分类准确率；不提供分类准确率指标。
- 5 个样例用于演示代码路径，不作为效果估计；演示基于预置样例数据。
