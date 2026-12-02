#!/usr/bin/env python3
"""录制 ExamRAG Agent 决策快切演示片（无声四段 + xfade 拼接；BGM 可后补）。

全程离线：只读 examrag/static/demo-agent-data.js 的预生成桩数据，
不读 .env、不调用真实模型、不启服务、不联网。

用法：
  python scripts/record_agent_film.py --mode record           # 生成无声成片
  python scripts/record_agent_film.py --mode mix --bgm PATH   # 后续加 CC0 无损 BGM
"""
from __future__ import annotations

import argparse
import shutil
import subprocess
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
FFMPEG = (
    r"C:\Users\hrh678\.workbuddy\binaries\python\versions\3.13.12"
    r"\Lib\site-packages\imageio_ffmpeg\binaries\ffmpeg-win-x86_64-v9.0.2.exe"
)
PAGE = (ROOT / "examrag" / "static" / "agent-film.html").as_uri()
RAW = ROOT / "assets" / "_raw"
SILENT = RAW / "_film_silent.webm"
FINAL = RAW / "_film_final.webm"
OUT = ROOT / "assets" / "demo-walkthrough.webm"
DOC_OUT = ROOT / "docs" / "assets" / "demo-walkthrough.webm"

# 四段时长；3 处 0.25s xfade 后总长 = 120.75 - 0.75 = 120.00s
SEGMENTS = [("A", 28.25), ("B", 34.25), ("C", 30.25), ("D", 28.00)]
# 首次打开页面时浏览器有约 1.8s 空白前导；后续三段预热后无前导。
START_TRIM = [1.8, 0.0, 0.0, 0.0]
XFADE_OFFSETS = [28.0, 62.0, 92.0]


def run(cmd: list[str]) -> None:
    print("+", " ".join(cmd))
    subprocess.run(cmd, check=True)


def probe(path: Path) -> None:
    # ffmpeg -i 只探测时不写输出，退出码为 1 属正常，不能当失败处理。
    result = subprocess.run(
        [str(FFMPEG), "-hide_banner", "-i", str(path)],
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
    )
    print(result.stdout)


def record_segments() -> list[Path]:
    RAW.mkdir(parents=True, exist_ok=True)
    paths: list[Path] = []
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=EDGE, headless=True)
        for name, duration in SEGMENTS:
            ctx = browser.new_context(
                record_video_dir=str(RAW),
                record_video_size={"width": 1280, "height": 720},
                viewport={"width": 1280, "height": 720},
                device_scale_factor=1,
            )
            page = ctx.new_page()
            page.goto(PAGE, wait_until="load")
            page.wait_for_function("window.__FILM__ && window.__FILM__.ready === true")
            page.evaluate(
                "(args) => window.__FILM__.playSegment(args[0], args[1])",
                [name, duration * 1000],
            )
            page.wait_for_function("window.__FILM__.done === true", timeout=int(duration * 1000) + 60000)
            video = page.video
            ctx.close()
            raw = Path(video.path())
            target = RAW / f"_seg_{name}.webm"
            shutil.move(str(raw), str(target))
            paths.append(target)
            print(f"segment {name}: {duration:.2f}s -> {target.name}")
        browser.close()
    return paths


def assemble(paths: list[Path]) -> Path:
    inputs: list[str] = []
    for path in paths:
        inputs += ["-i", str(path)]
    filters = []
    for i, (_, duration) in enumerate(SEGMENTS):
        filters.append(
            f"[{i}:v]trim=start={START_TRIM[i]}:duration={duration},setpts=PTS-STARTPTS,"
            f"tpad=stop_mode=clone:stop_duration=2,"
            f"trim=start=0:duration={duration},setpts=PTS-STARTPTS,"
            f"fps=25,format=yuv420p,setsar=1[{chr(97 + i)}]"
        )
    chain = f"[{chr(97)}][{chr(98)}]xfade=transition=fade:duration=0.25:offset={XFADE_OFFSETS[0]}[v1]"
    chain += f";[v1][{chr(99)}]xfade=transition=fade:duration=0.25:offset={XFADE_OFFSETS[1]}[v2]"
    chain += f";[v2][{chr(100)}]xfade=transition=fade:duration=0.25:offset={XFADE_OFFSETS[2]}[v]"
    filter_complex = ";".join(filters) + ";" + chain
    run(
        [str(FFMPEG), "-y", "-hide_banner", "-loglevel", "error"]
        + inputs
        + [
            "-filter_complex", filter_complex,
            "-map", "[v]", "-an",
            "-c:v", "libvpx-vp9", "-crf", "30", "-b:v", "0",
            "-row-mt", "1", "-deadline", "good", "-cpu-used", "4",
            "-pix_fmt", "yuv420p", str(SILENT),
        ]
    )
    return SILENT


def mix_bgm(source: Path, bgm: Path, output: Path) -> Path:
    if not bgm.exists():
        raise FileNotFoundError(f"BGM 文件不存在：{bgm}")
    run(
        [
            str(FFMPEG), "-y", "-hide_banner", "-loglevel", "error",
            "-i", str(source), "-stream_loop", "-1", "-i", str(bgm),
            "-filter_complex",
            "[1:a]atrim=0:121,asetpts=PTS-STARTPTS,"
            "loudnorm=I=-15:TP=-1.5:LRA=11,"
            "afade=t=in:st=0:d=1.2,afade=t=out:st=116.5:d=3.5[a]",
            "-map", "0:v", "-map", "[a]",
            "-c:v", "copy", "-c:a", "libopus", "-b:a", "192k",
            "-t", "120", str(output),
        ]
    )
    return output


def publish(output: Path) -> None:
    OUT.parent.mkdir(parents=True, exist_ok=True)
    DOC_OUT.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(output, OUT)
    shutil.copy2(output, DOC_OUT)
    print(f"published -> {OUT}")
    print(f"published -> {DOC_OUT}")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["record", "assemble", "mix", "publish"], default="record")
    ap.add_argument("--bgm", type=Path, default=RAW / "bgm_cc0_master.wav")
    ap.add_argument("--source", type=Path, default=SILENT)
    ap.add_argument("--out", type=Path, default=FINAL)
    ap.add_argument("--no-publish", action="store_true")
    args = ap.parse_args()

    RAW.mkdir(parents=True, exist_ok=True)

    if args.mode == "record":
        start = time.monotonic()
        segments = record_segments()
        assemble(segments)
        print(f"无声成片完成，墙钟 {time.monotonic() - start:.1f}s -> {SILENT}")
        if args.bgm.exists():
            mix_bgm(SILENT, args.bgm, args.out)
        else:
            print("未找到 BGM，暂用无声成片作为交付（可稍后 --mode mix 补入）")
            shutil.copy2(SILENT, args.out)
    elif args.mode == "assemble":
        existing = [RAW / f"_seg_{name}.webm" for name, _ in SEGMENTS]
        if not all(p.exists() for p in existing):
            raise FileNotFoundError("四段原始录制缺失，请先 --mode record")
        assemble(existing)
        shutil.copy2(SILENT, args.out)
    elif args.mode == "mix":
        mix_bgm(args.source, args.bgm, args.out)
    else:
        if not args.source.exists():
            raise FileNotFoundError(f"待发布文件不存在：{args.source}")
        args.out = args.source

    probe(args.out)
    if not args.no_publish:
        publish(args.out)


if __name__ == "__main__":
    main()
