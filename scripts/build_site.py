#!/usr/bin/env python3
"""Build the static portfolio site in docs/ for GitHub Pages.

Source of truth is the Markdown in the repository. This script only renders it
into self-contained HTML so the public entry links do not depend on WorkBuddy.
"""
from __future__ import annotations

import re
import shutil
from pathlib import Path

import markdown

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
SITE_BASE = "https://huiren789.github.io/exam-rag"
REPO_BLOB = "https://github.com/huiren789/exam-rag/blob/main/"

PAGES: list[tuple[str, str, str]] = [
    ("PORTFOLIO.md", "index.html", "作品集首页"),
    ("PRD.md", "prd.html", "PRD"),
    ("examples/eval_report.md", "eval-report.html", "评测报告"),
    ("docs/agent-demo.md", "agent-demo.html", "Agent 决策演示"),
]
# user-research.html 与 competitor-analysis.html 为独立维护的专题页：
# 其内容已按真实用户证据扩展，重跑本脚本不应将其覆盖回 Markdown 旧版。


# Longest keys first so that e.g. prototype/index.html wins over prototype/.
LINK_MAP: list[tuple[str, str]] = [
    ("https://workbuddy.link/p/8G0HiXctEmJpAWPAE8CCr8", "index.html"),
    ("https://workbuddy.link/p/sQrlrOUjRiTUTLeBrtpfwW", "prd.html"),
    ("https://workbuddy.link/p/XIPS5h26vBJ8ZND0mopQAx", "eval-report.html"),
    ("https://workbuddy.link/p/EgmU9TD4urwfmKRQYUyCGt", "user-research.html"),
    (
        "https://examrag-prototype.app.workbuddy.host/?sharecode=RV44J2ZAG6",
        "prototype/index.html",
    ),
    ("prototype/index.html", "prototype/index.html"),
    ("examples/eval_report.md", "eval-report.html"),
    ("docs/agent-demo.md", "agent-demo.html"),
    ("examples/user_research.md", "user-research.html"),
    ("examples/competitor_analysis.md", "competitor-analysis.html"),
    ("examples/user_feedback.md", REPO_BLOB + "examples/user_feedback.md"),
    ("user_feedback.md", REPO_BLOB + "examples/user_feedback.md"),
    ("examples/iteration_log.md", REPO_BLOB + "examples/iteration_log.md"),
    ("examples/calc_table.md", REPO_BLOB + "examples/calc_table.md"),
    ("calc_table.md", REPO_BLOB + "examples/calc_table.md"),
    ("real_run.txt", REPO_BLOB + "examples/real_run.txt"),
    ("docs/agent-demo.html", "agent-demo.html"),
    ("agent-eval.html", "agent-eval.html"),
    ("PORTFOLIO.md", "index.html"),
    ("PRD.md", "prd.html"),
    (".github/workflows/tests.yml", REPO_BLOB + ".github/workflows/tests.yml"),
    ("tests/", "https://github.com/huiren789/exam-rag/tree/main/tests"),
]

CSS = """
:root{--accent:#2563eb;--accent-dark:#1d4ed8;--ink:#1e293b;--muted:#64748b;
--line:#e2e8f0;--bg:#f8fafc;--card:#fff}
*{box-sizing:border-box}
body{margin:0;font-family:-apple-system,BlinkMacSystemFont,"Segoe UI","PingFang SC","Microsoft YaHei",sans-serif;
color:var(--ink);background:var(--bg);line-height:1.75;-webkit-font-smoothing:antialiased}
header.topbar{position:sticky;top:0;z-index:10;background:rgba(255,255,255,.96);
backdrop-filter:blur(8px);border-bottom:1px solid var(--line)}
.topbar-inner{max-width:980px;margin:0 auto;padding:12px 20px;display:flex;align-items:center;
justify-content:space-between;gap:16px;flex-wrap:wrap}
.brand{font-weight:700;font-size:16px;color:var(--ink);text-decoration:none;white-space:nowrap}
.brand span{color:var(--accent)}
nav{display:flex;gap:4px;overflow-x:auto;max-width:100%}
nav a{font-size:13px;color:var(--muted);text-decoration:none;padding:6px 10px;border-radius:8px;white-space:nowrap}
nav a:hover{background:#eff6ff;color:var(--accent)}
nav a.active{background:var(--accent);color:#fff}
main{max-width:980px;margin:32px auto 64px;padding:0 20px}
.paper{background:var(--card);border:1px solid var(--line);border-radius:16px;padding:40px 48px;
box-shadow:0 4px 24px rgba(15,23,42,.05)}
h1{font-size:30px;line-height:1.35;margin:0 0 20px;padding-bottom:16px;border-bottom:3px solid var(--accent)}
h2{font-size:22px;margin:36px 0 16px;padding-left:12px;border-left:4px solid var(--accent)}
h3{font-size:18px;margin:28px 0 12px}
p{margin:12px 0}
a{color:var(--accent);text-decoration:none}
a:hover{text-decoration:underline}
blockquote{margin:16px 0;padding:12px 20px;background:#f1f5f9;border-left:4px solid #94a3b8;
border-radius:0 8px 8px 0;color:#475569}
blockquote p{margin:6px 0}
table{width:100%;border-collapse:collapse;margin:20px 0;font-size:14px;display:block;overflow-x:auto}
th,td{border:1px solid var(--line);padding:10px 12px;text-align:left;vertical-align:top}
th{background:#f8fafc;font-weight:600}
tr:nth-child(even) td{background:#fcfdfe}
code{background:#f1f5f9;padding:2px 6px;border-radius:4px;font-size:13px;
font-family:ui-monospace,SFMono-Regular,Consolas,monospace}
pre{background:#0f172a;color:#e2e8f0;padding:16px;border-radius:10px;overflow-x:auto}
pre code{background:none;padding:0;color:inherit}
ul,ol{padding-left:24px}
li{margin:6px 0}
hr{border:0;border-top:1px solid var(--line);margin:32px 0}
footer{text-align:center;color:var(--muted);font-size:13px;padding:24px 20px 40px}
@media(max-width:720px){.paper{padding:24px 18px}h1{font-size:24px}main{margin-top:20px}}
"""

NAV_ITEMS = [
    ("index.html", "首页"),
    ("studio/index.html", "Studio 演示"),
    ("prd.html", "PRD"),
    ("eval-report.html", "评测报告"),
    ("agent-eval.html", "评测体系"),
    ("user-research.html", "用户调研"),
    ("competitor-analysis.html", "竞品分析"),
    ("design-tools.html", "工具能力"),
    ("prototype/index.html", "可交互原型"),
]


def nav_html(current: str) -> str:
    links = []
    for href, label in NAV_ITEMS:
        active = ' class="active"' if href == current else ""
        links.append(f'<a href="{href}"{active}>{label}</a>')
    return "".join(links)


def rewrite(html: str) -> str:
    pattern = re.compile(r'href="([^"]+)"')

    def repl(match: re.Match[str]) -> str:
        url = match.group(1)
        for old, new in LINK_MAP:
            if url == old:
                return f'href="{new}"'
            if url.startswith(old + "#"):
                return f'href="{new}{url[len(old):]}"'
        return match.group(0)

    return pattern.sub(repl, html)


def build_page(src: str, out: str, title: str) -> None:
    text = (ROOT / src).read_text(encoding="utf-8")
    body = markdown.markdown(
        text,
        extensions=["tables", "fenced_code", "sane_lists", "attr_list"],
        output_format="html5",
    )
    body = rewrite(body)
    page = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="description" content="ExamRAG：RAG ＋ 评测体系的 AI 应用，可迁移到知识库问答、Agent 效果评测与 Bad Case 归因。公开设计、评测与原始证据。">
<title>{title} · ExamRAG 作品集</title>
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E%3Crect width='64' height='64' rx='14' fill='%232563eb'/%3E%3Ctext x='32' y='44' font-size='36' font-family='sans-serif' font-weight='bold' text-anchor='middle' fill='white'%3EE%3C/text%3E%3C/svg%3E">
<meta property="og:type" content="website">
<meta property="og:site_name" content="ExamRAG 作品集">
<meta property="og:title" content="{title} · ExamRAG 作品集">
<meta property="og:description" content="ExamRAG：RAG ＋ 评测体系的 AI 应用，可迁移到知识库问答、Agent 效果评测与 Bad Case 归因。公开设计、评测与原始证据。">
<meta property="og:image" content="https://huiren789.github.io/exam-rag/assets/og-cover.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:url" content="https://huiren789.github.io/exam-rag/{out}">
<meta name="twitter:card" content="summary_large_image">
<style>{CSS}</style>
</head>
<body>
<header class="topbar"><div class="topbar-inner">
<a class="brand" href="index.html">ExamRAG <span>· 作品集</span></a>
<nav>{nav_html(out)}</nav>
</div></header>
<main><article class="paper">{body}</article></main>
<footer>独立公开网页 · 源码与原始证据见 <a href="https://github.com/huiren789/exam-rag">GitHub 仓库</a> · 页面由仓库 Markdown 生成</footer>
</body>
</html>
"""
    (DOCS / out).write_text(page, encoding="utf-8")
    print(f"built {out}")


def main() -> None:
    DOCS.mkdir(exist_ok=True)
    for src, out, title in PAGES:
        build_page(src, out, title)

    # Copy the interactive prototype and the media it needs.
    proto_dst = DOCS / "prototype"
    if proto_dst.exists():
        shutil.rmtree(proto_dst)
    shutil.copytree(ROOT / "prototype", proto_dst)

    assets_dst = DOCS / "assets"
    assets_dst.mkdir(exist_ok=True)
    for name in (
        "demo-walkthrough.webm",
        "demo.png",
        "demo_compare.png",
        "demo_refusal.png",
        "proto_ask.png",
        "proto_home.png",
        "proto_trace.png",
    ):
        src = ROOT / "assets" / name
        if src.exists():
            shutil.copy2(src, assets_dst / name)

    print("site ready at", DOCS)


if __name__ == "__main__":
    main()
