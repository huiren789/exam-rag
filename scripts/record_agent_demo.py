"""录制 2 分钟 Agent 决策演示，并可选混入免费 BGM。

流程：启动离线桩服务 -> Playwright/Edge headless 录无声 webm
      -> DOM 注入字幕与章节角标 -> ffmpeg 混 BGM -> 输出目标文件。
全程不调用真实模型，不读取密钥。

用法：
  python scripts/record_agent_demo.py --check              # 只测时长与流程，不产成片
  python scripts/record_agent_demo.py --bgm <mp3> --out <webm>
"""

import argparse
import os
import re
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from examples.agent_demo_cases import CASES  # noqa: E402

PYTHON = sys.executable
EDGE = os.environ.get(
    "EDGE_PATH",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
)
FFMPEG = os.environ.get(
    "FFMPEG_PATH",
    r"C:\Users\hrh678\.workbuddy\binaries\python\versions\3.13.12"
    r"\Lib\site-packages\imageio_ffmpeg\binaries\ffmpeg-win-x86_64-v9.0.2.exe",
)
RAW_DIR = ROOT / "assets" / "_raw"
PAGE = (ROOT / "examrag" / "static" / "demo-agent.html").as_uri()

CAPTIONS = [
    (8, "ExamRAG Agent：问题进来，程序自己决定调哪个工具", "片头"),
    (20, "先看问题：需要综合两块资料", "01 问题进入"),
    (28, "Agent 判断：要综合多块 -> 选择「检索工具」", "02 Agent 判断"),
    (50, "调用检索工具：准备上下文 -> 离线桩回答 -> 生成依据句", "03 调用工具"),
    (70, "答案＋溯源：每一句都能翻回资料原文", "04 答案＋溯源"),
    (86, "高光①：只问原话时，Agent 改用「查询工具」，不生成", "05 切换工具"),
    (102, "高光②：资料外问题直接拒答，不编造", "06 拒答"),
    (112, "决策与回答均由离线桩产生，未调用真实模型；5 个样例，非生产级", "边界声明"),
    (120, "源码 github.com/huiren789/exam-rag · 设计思路见 docs/agent-demo.md", "收尾"),
]


def case_of(case_id):
    for case in CASES:
        if case["id"] == case_id:
            return case
    raise KeyError(case_id)


def run_case(page, case_id):
    """用预生成的真实 Agent 输出驱动页面，无需本地服务。"""
    case = case_of(case_id)
    evaluate(page, "async (args) => { await window.__DEMO__.run(args[0], args[1]); }",
             [case["question"], case_id])


def inject_caption(page, text, chapter):
    page.evaluate(
        """([text, chapter]) => {
          let bar = document.getElementById('demo-subtitle');
          if (!bar) {
            bar = document.createElement('div');
            bar.id = 'demo-subtitle';
            bar.style.cssText = 'position:fixed;left:0;right:0;bottom:0;z-index:2147483647;'
              + 'background:rgba(15,23,42,.86);color:#fff;padding:13px 28px;'
              + 'font:600 25px/1.4 "Microsoft YaHei",sans-serif;text-align:center;pointer-events:none;';
            document.body.appendChild(bar);
          }
          bar.textContent = text;
          let cb = document.getElementById('demo-chapter');
          if (!cb) {
            cb = document.createElement('div');
            cb.id = 'demo-chapter';
            cb.style.cssText = 'position:fixed;top:56px;right:24px;z-index:2147483647;'
              + 'background:#0f766e;color:#fff;padding:6px 14px;border-radius:999px;'
              + 'font:600 16px "Microsoft YaHei",sans-serif;';
            document.body.appendChild(cb);
          }
          cb.textContent = chapter;
        }""",
        [text, chapter],
    )


def evaluate(page, expr, arg=None):
    if arg is None:
        return page.evaluate(expr)
    return page.evaluate(expr, arg)


def record(check_only=False):
    from playwright.sync_api import sync_playwright

    RAW_DIR.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=EDGE, headless=True)
        ctx = browser.new_context(
            record_video_dir=str(RAW_DIR),
            record_video_size={"width": 1280, "height": 720},
            viewport={"width": 1280, "height": 720},
            device_scale_factor=1,
        )
        page = ctx.new_page()
        page.goto(PAGE, wait_until="load")
        evaluate(page, "document.body.style.zoom = '1'")

        start = time.monotonic()

        # 片头先给结果：直接展示完整答案卡与溯源，再从头逐步演示。
        run_case(page, "c1")
        evaluate(page, "window.__DEMO__.revealDecision(); window.__DEMO__.revealTrace(); window.__DEMO__.revealAnswer();")

        idx = 0
        for target, caption, chapter in CAPTIONS:
            inject_caption(page, caption, chapter)
            if idx == 1:
                run_case(page, "c1")
            elif idx == 2:
                evaluate(page, "window.__DEMO__.revealDecision();")
            elif idx == 3:
                evaluate(page, "window.__DEMO__.revealTrace(1);")
                page.wait_for_timeout(5000)
                evaluate(page, "window.__DEMO__.revealTrace(2);")
                page.wait_for_timeout(5000)
                evaluate(page, "window.__DEMO__.revealTrace(3);")
            elif idx == 4:
                evaluate(page, "window.__DEMO__.revealAnswer(); window.__DEMO__.highlight('掌握·重测信度');")
            elif idx == 5:
                run_case(page, "c2")
                evaluate(page, "window.__DEMO__.revealDecision(); window.__DEMO__.revealTrace(); window.__DEMO__.revealAnswer();")
            elif idx == 6:
                run_case(page, "c3")
                evaluate(page, "window.__DEMO__.revealDecision(); window.__DEMO__.revealTrace(); window.__DEMO__.revealAnswer();")
            elif idx == 7:
                evaluate(page, "document.querySelector('details').open = true;")

            remaining = target - (time.monotonic() - start)
            if remaining > 0:
                page.wait_for_timeout(int(remaining * 1000))
            print("beat %02d -> %3ds  %s" % (idx, target, chapter))
            idx += 1

        elapsed = time.monotonic() - start
        video = page.video
        ctx.close()
        raw_path = Path(video.path())
        browser.close()

    print("墙钟时长：%.2f 秒" % elapsed)
    if check_only:
        raw_path.unlink(missing_ok=True)
        return None
    return raw_path


def mix(raw_path, bgm_path, out_path):
    silent = RAW_DIR / "_agent_silent.webm"
    subprocess.run(
        [FFMPEG, "-y", "-i", str(raw_path), "-c:v", "copy", "-an", str(silent)],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    filt = (
        "[1:a]lowpass=f=6000,volume=0.70,"
        "afade=t=in:st=0:d=1.5,afade=t=out:st=117:d=3[a]"
    )
    subprocess.run(
        [
            FFMPEG, "-y", "-i", str(silent), "-stream_loop", "-1", "-i", str(bgm_path),
            "-filter_complex", filt, "-map", "0:v", "-map", "[a]",
            "-c:v", "copy", "-c:a", "libopus", "-b:a", "96k",
            "-t", "120", "-shortest", str(out_path),
        ],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE,
    )
    return out_path


def describe(path):
    proc = subprocess.run(
        [FFMPEG, "-hide_banner", "-i", str(path)],
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
    )
    for line in proc.stdout.splitlines():
        if "Duration:" in line or "Stream #" in line:
            print("  " + line.strip())


def main():
    parser = argparse.ArgumentParser(description="录制 Agent 决策演示")
    parser.add_argument("--check", action="store_true", help="只测时长，不产成片")
    parser.add_argument("--bgm", help="BGM 文件（mp3），提供则混音")
    parser.add_argument("--out", help="成片输出路径（webm）")
    args = parser.parse_args()

    if not args.check and not (args.bgm and args.out):
        parser.error("正式录制需同时提供 --bgm 与 --out")

    raw = record(check_only=args.check)
    if args.check:
        return
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    mix(raw, Path(args.bgm), out)
    print("成片：" + str(out))
    describe(out)

    # 检查开头 5 秒实际响度：旧版曾因渐强被误判为无声。
    proc = subprocess.run(
        [FFMPEG, "-hide_banner", "-t", "5", "-i", str(out), "-af", "volumedetect", "-f", "null", "-"],
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
    )
    for line in proc.stdout.splitlines():
        if "mean_volume" in line or "max_volume" in line:
            print("  " + line.strip())


if __name__ == "__main__":
    main()
