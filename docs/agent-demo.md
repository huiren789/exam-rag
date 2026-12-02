# ExamRAG Agent 决策演示：设计思路与证据链

> 一句话结论：在原有「检索 → 回答」之上加一层**单步路由**，让程序自己决定调「检索工具 / 查询工具 / 拒答」中的哪一个；5 个离线样例跑通三条分支，2 分钟快切剪辑（42 镜头）展示完整链路。范围为单步路由的三条代码路径。

## 1. 三分支定义与判定口径

| 动作 | 什么时候选 | 实际调用 | 是否调模型 |
| --- | --- | --- | --- |
| `retrieve` | 需要综合多块资料、用语言组织答案并注明依据 | `service.answer_question()`（检索上下文 → 生成 → 证据句） | 经注入的 `ask_fn`（演示为桩） |
| `query` | 只需从资料里直接取一个明确定义、公式或原句 | `service.retrieve_only()`（本地查询） | **不调用** |
| `refuse` | 明显超出资料范围（实时信息、课程外事实、主观建议） | 无工具 | **不调用**，证据列表全空 |

判定提示词在 `examrag/agent.py` 的 `DECISION_PROMPT`，只给资料标签目录，不塞全文；输出固定 JSON：

```json
{"action": "retrieve|query|refuse", "reason": "一句中文理由"}
```

**为什么「查询工具」映射到 `retrieve_only()` 而不是 `/prompt`**：`/prompt` 只是把提示词组装好交给外部模型，本身不产出答案，且检索职责与 `retrieve` 重叠。`retrieve_only()` 返回可直接核对的原文句与标签，不调用模型。

## 2. 失败兜底

决策输出解析失败、字段缺失、枚举非法或 `ask_fn` 抛异常时，统一**保守回退到 `retrieve`**，并在 `trace.reason` 写明异常类型、`trace.decision_raw` 保留原始输出，便于逐条核对。

## 3. 证据链四层

1. **问题**：原始问题文本与样例编号，页面固定显示「演示数据 · 离线桩 · 未调用真实模型」角标。
2. **原始决策**：`trace.decision_raw` 是桩/模型返回的完整 JSON，页面 `<details>` 可展开，不修饰、不补全。
3. **工具轨迹**：`trace.steps` 依次记录 `decide → route:* → prepare_question / retrieve_only / refuse → ask_fn → evidence_for_question`，录屏里逐步点亮。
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

重录命令见 `scripts/record_agent_film.py`：新增独立页面 `examrag/static/agent-film.html`（`window.__FILM__` 时间轴驱动，只读离线桩数据），Playwright + Edge headless 录四段无声 webm，ffmpeg 做 3 处 0.25s xfade 拼接；成片同名覆盖 `assets/` 与 `docs/assets/` 两份。

## 6. 视频规格

成片 120 秒，1280×720 / 25fps / VP9 视频流 + Opus 192 kbps 音轨，纯字幕与角标，无旁白。

## 7. 范围与口径

- 这是**单步路由**：一次提问只做一次决策、只调一个工具；`smart.py` 里的关键词分支属于检索策略，不计入 Agent 分支。
- 桩决策只证明**路由代码路径跑通**，不证明模型分类准确率；不提供分类准确率指标。
- 5 个样例用于演示代码路径，不作为效果估计；视频使用离线桩数据，未调用真实模型。
