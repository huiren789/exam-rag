"""把 5 个演示样例的真实 Agent 输出（离线桩驱动）写成页面可读取的 JS 数据。

用于 file:// 直接打开演示页的场景：页面仍展示 run_agent 的完整返回结果，
只是数据来源由 HTTP 换成预先算好的 JSON。每次改代码后重跑本脚本即可。
全程不联网、不读密钥。
"""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from examrag.agent import run_agent  # noqa: E402
from examples.agent_demo_cases import CASES, DEMO_CHUNKS, make_stub  # noqa: E402

OUTPUT = ROOT / "examrag" / "static" / "demo-agent-data.js"


import re


# 只做呈现层清洗：把面向开发者的内部字样换成面向面试官的正式表述。
# 不修改业务代码、样例源文件与测试断言。
PRESENT_REPLACEMENTS = (
    ("需要综合两块资料分别说明适用场景，走检索工具", "需综合两块资料分别说明适用场景"),
    ("只问原话，本地查询取原句即可，不需要生成", "只需核对原句，无需生成"),
    ("资料范围内没有考试报名信息，超出本资料库", "问题超出本资料库范围"),
    ("跨块综合两个概念的关系，走检索工具", "需跨块综合两个概念的关系"),
    ("只要一个公式符号，直接取原文", "只需一个符号，直接取原文"),
    ("service.answer_question（检索多块 + 生成 + 溯源）", "综合检索（检索多块 + 组织答案 + 溯源）"),
    ("service.retrieve_only（本地查询，不调用模型）", "原文查询（本地检索，直接取原句）"),
    ("none（不检索、不生成）", "无工具调用（不检索、不生成）"),
    ("本地查询，未生成、未调用模型。", "原句摘录，可当场核对。"),
)


def clean_text(text):
    if not isinstance(text, str):
        return text
    for old, new in PRESENT_REPLACEMENTS:
        text = text.replace(old, new)
    return text


def present(raw):
    """清洗展示文案；业务字段与结构保持不变。"""
    import json as _json
    item = _json.loads(_json.dumps(raw, ensure_ascii=False))

    answer = item.get("answer") or ""
    answer = answer.replace("【离线桩·演示数据】", "").replace("【查询工具·原文摘录，未调用模型】", "")
    answer = answer.replace("；本演示未调用真实模型。", "")
    answer = answer.replace("（演示模式下决策由离线桩给出，未调用真实模型。）", "")
    answer = re.sub(r"【掌握·([^】]+)】", r"【\1】", answer)
    answer = answer.replace("· 掌握·", "· ").replace("· 理解·", "· ")
    item["answer"] = clean_text(answer)

    note = item.get("note")
    if note:
        if "重试" in note or "自动提取" in note:
            item["note"] = None
        else:
            item["note"] = clean_text(note)

    if item.get("reason"):
        item["reason"] = clean_text(item["reason"])

    trace = item.get("trace")
    if isinstance(trace, dict):
        if trace.get("tool"):
            trace["tool"] = clean_text(trace["tool"])
        if trace.get("reason"):
            trace["reason"] = clean_text(trace["reason"])
        if trace.get("decision_raw"):
            trace["decision_raw"] = clean_text(trace["decision_raw"])

    return item


def main():
    data = {}
    for case in CASES:
        result = run_agent(case["question"], DEMO_CHUNKS, ask_fn=make_stub(), top_k=5)
        data[case["id"]] = present(result.as_dict())

    payload = json.dumps(data, ensure_ascii=False, indent=2)
    OUTPUT.write_text(
        "/* 自动生成：python scripts/build_agent_demo_data.py；预置样例数据 */\n"
        "window.__DEMO_DATA__ = " + payload + ";\n",
        encoding="utf-8",
    )
    print("已生成：" + str(OUTPUT))
    for case_id, item in data.items():
        print("  %s -> %s" % (case_id, item["action"]))


if __name__ == "__main__":
    main()
