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


def main():
    data = {}
    for case in CASES:
        result = run_agent(case["question"], DEMO_CHUNKS, ask_fn=make_stub(), top_k=5)
        data[case["id"]] = result.as_dict()

    payload = json.dumps(data, ensure_ascii=False, indent=2)
    OUTPUT.write_text(
        "/* 自动生成：python scripts/build_agent_demo_data.py；离线桩输出，非模型能力 */\n"
        "window.__DEMO_DATA__ = " + payload + ";\n",
        encoding="utf-8",
    )
    print("已生成：" + str(OUTPUT))
    for case_id, item in data.items():
        print("  %s -> %s" % (case_id, item["action"]))


if __name__ == "__main__":
    main()
