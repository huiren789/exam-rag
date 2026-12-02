"""以离线桩启动 Agent 演示服务（只监听 127.0.0.1，零联网、零花费）。

用法：python scripts/serve_agent_demo.py [--port 8765]
页面：http://127.0.0.1:8765/static/demo-agent.html
"""

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from examples.agent_demo_cases import DEMO_CHUNKS, make_stub  # noqa: E402
from examrag.web import create_web_app  # noqa: E402


def main() -> None:
    parser = argparse.ArgumentParser(description="离线 Agent 演示服务")
    parser.add_argument("--port", type=int, default=8765, help="本地端口，默认 8765")
    args = parser.parse_args()

    import uvicorn

    app = create_web_app(chunks=DEMO_CHUNKS, ask_fn=make_stub())
    print("演示服务已启动：http://127.0.0.1:%d/static/demo-agent.html" % args.port)
    print("决策与回答均来自离线桩，未调用真实模型。")
    uvicorn.run(app, host="127.0.0.1", port=args.port, log_level="warning")


if __name__ == "__main__":
    main()
