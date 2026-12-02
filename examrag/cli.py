"""命令行界面：argparse 单次查询 + 原交互式 REPL + 离线 dry-run。"""

import argparse
from typing import Callable, List, Sequence

from . import agent as agent_mod, config, ingest as ingest_mod, service, vector
from .llm import ExamRAGError, ask as default_ask
from .models import Chunk
from .retrieval import tags_of

AskFn = Callable[[str], str]

INTRO = (
    "输入问题直接问知识点；「出题 <主题>」出复习题；「XX的重难点」列考试重点；"
    "输入「退出」结束。资料没有的答「未提及」。详情见 README。"
)


def build_parser() -> argparse.ArgumentParser:
    """构造命令行参数解析器。"""
    parser = argparse.ArgumentParser(
        prog="examrag",
        description="ExamRAG — 有据可依的复习搭档。只依据本地资料作答，每个答案都能翻回原文核对。",
    )
    parser.add_argument("-q", "--question", metavar="问题", help="单次提问，回答后退出")
    parser.add_argument(
        "--exam", nargs="?", const="", default=None, metavar="主题",
        help="出题模式；可直接跟主题，例如 --exam 信度",
    )
    parser.add_argument("--topic", metavar="主题", help="查询某主题的知识点或重难点")
    parser.add_argument(
        "--agent", action="store_true",
        help="Agent 决策演示：先决定调检索／查询／拒答，再输出轨迹与溯源；"
             "配合 --dry-run 使用离线桩，无需 API Key",
    )
    parser.add_argument("--top-k", type=int, default=3, metavar="N", help="检索资料块数量（默认 3）")
    parser.add_argument("--material", metavar="路径", help="自定义资料文件路径（覆盖环境变量）")
    parser.add_argument(
        "--dry-run", action="store_true",
        help="只显示检索结果与提示词，不调用模型；无需 API Key，可离线演示",
    )
    parser.add_argument(
        "--semantic", action="store_true",
        help="用 TF-IDF 语义检索挑块（默认词面匹配）；同为离线、零依赖",
    )
    parser.add_argument(
        "--vector", action="store_true",
        help="用 embedding 向量检索（真实模式需先 pip install -e '.[vector]'，首次会下载模型；"
             "配合 --dry-run 时改用离线向量桩，无需安装依赖）",
    )
    parser.add_argument(
        "--import", metavar="文件", dest="import_path",
        help="把 PDF / Word / TXT 教材提取成资料草稿（需 pip install -e '.[import]'）；"
             "标签一律标「待标注」，须按学习目标人工核定后再并入资料库",
    )
    parser.add_argument(
        "--output", metavar="路径", help="配合 --import 指定草稿输出路径，默认与源文件同目录",
    )
    parser.add_argument("--version", action="version", version="ExamRAG " + config.VERSION)
    return parser


def _print_evidence(question: str, related: Sequence[Chunk]) -> None:
    """打印逐句依据，方便用户翻回原文核对。"""
    items = service.evidence_for_question(question, related)
    if not items:
        return
    lines = []
    for item in items:
        sentence = item["sentence"]
        if len(sentence) > 42:
            sentence = sentence[:42] + "…"
        lines.append(item["tag"] + "：" + sentence + "（重合 " + str(item["score"]) + "）")
    print("（依据句：" + "；".join(lines) + "）")


def _dry_run_ask(prompt: str) -> str:
    """dry-run 的模型桩：打印提示词，返回空串，绝不联网。"""
    print("\n--- 真实模式下将发送给模型的提示词 ---")
    print(prompt)
    print("--- （已跳过 API 调用，dry-run 模式）---\n")
    return ""


def _run_exam(
    topic: str,
    chunks: Sequence[Chunk],
    top_k: int,
    ask_fn: AskFn,
    dry_run: bool,
    semantic_mode: bool = False,
    vector_mode: bool = False,
    embed_fn=None,
) -> None:
    """出题模式：按掌握等级加权检索，再让模型出题。"""
    related, levels, prompt = service.prepare_exam(
        topic, chunks, top_k=top_k,
        semantic_mode=semantic_mode, vector_mode=vector_mode, embed_fn=embed_fn,
    )
    print("（检索到：" + tags_of(related) + "｜等级：" + levels + "）")
    _print_evidence(topic, related)
    answer = ask_fn(prompt)
    if not dry_run:
        print("\nAI：", answer, "\n")


def _run_question(
    question: str,
    chunks: Sequence[Chunk],
    top_k: int,
    ask_fn: AskFn,
    dry_run: bool,
    semantic_mode: bool = False,
    vector_mode: bool = False,
    embed_fn=None,
) -> None:
    """普通问答：检索上下文、拼提示词、输出回答。"""
    related, note, prompt = service.prepare_question(
        question, chunks, top_k=top_k, ask_fn=ask_fn,
        semantic_mode=semantic_mode, vector_mode=vector_mode, embed_fn=embed_fn,
    )
    if note:
        print(note)
    print("（检索到：" + tags_of(related) + "）")
    _print_evidence(question, related)
    answer = ask_fn(prompt)
    if not dry_run:
        print("\nAI：", answer, "\n")


def _run_agent_cli(
    question: str,
    chunks: Sequence[Chunk],
    top_k: int,
    ask_fn: AskFn,
    dry_run: bool,
    semantic_mode: bool = False,
    vector_mode: bool = False,
    embed_fn=None,
) -> None:
    """Agent 模式：打印决策卡、工具轨迹、答案与依据，便于命令行复现。"""
    result = agent_mod.run_agent(
        question, chunks, ask_fn=ask_fn, top_k=top_k,
        semantic_mode=semantic_mode, vector_mode=vector_mode, embed_fn=embed_fn,
    )
    print("问题：" + question)
    print("Agent 判断：" + result.action.value + "｜" + result.reason)
    print("工具：" + result.trace.tool)
    print("轨迹：" + " -> ".join(result.trace.steps))
    print("原始决策：" + (result.trace.decision_raw or "（空）"))
    print("\n答案：" + result.answer)
    if result.note:
        print("说明：" + result.note)
    if result.evidence:
        for item in result.evidence:
            print("依据：%s：%s" % (item["tag"], item["sentence"]))
    if dry_run:
        print("（dry-run 模式：全部输出来自离线桩，未调用模型）")


def _repl(chunks: List[Chunk], top_k: int, ask_fn: AskFn, dry_run: bool,
          semantic_mode: bool = False, vector_mode: bool = False,
          embed_fn=None) -> None:
    """交互式命令行循环，保留原版使用习惯。"""
    print("已加载 %d 块资料。" % len(chunks))
    print(INTRO)
    while True:
        try:
            cmd = input("你：").strip()
        except EOFError:
            break
        if not cmd:
            continue
        if cmd == "退出":
            break
        if cmd.startswith("出题"):
            topic = cmd[2:].strip()
            if not topic:
                print("请在「出题」后写上主题，例如：出题 信度")
                continue
            _run_exam(topic, chunks, top_k, ask_fn, dry_run, semantic_mode, vector_mode, embed_fn)
        else:
            _run_question(cmd, chunks, top_k, ask_fn, dry_run, semantic_mode, vector_mode, embed_fn)


def main(argv: List[str] = None) -> int:
    """程序入口；返回进程退出码，便于 python -m examrag 使用。"""
    args = build_parser().parse_args(argv)
    if args.top_k < 1:
        print("错误：--top-k 必须大于等于 1。")
        return 1

    if args.import_path:
        try:
            from pathlib import Path
            target = ingest_mod.ingest(Path(args.import_path),
                                       Path(args.output) if args.output else None)
        except ExamRAGError as exc:
            print("错误：" + str(exc))
            return 1
        print("草稿已生成：" + str(target))
        print("提示：标签一律为「了解·待标注」，请按课本学习目标核定等级与知识点名称，"
              "确认后再并入资料库。草稿不会自动进入检索。")
        return 0

    if args.dry_run:
        # Agent 的 dry-run 用会返回决策 JSON 的桩；否则决策必然回退，演示价值很低。
        ask_fn: AskFn = agent_mod.AgentStub() if args.agent else _dry_run_ask
    else:
        ask_fn = default_ask
    # dry-run 的铁律是绝不联网：向量模式也改用离线向量桩，
    # 避免 --dry-run --vector 在装有 sentence-transformers 的机器上真实加载/下载模型。
    embed_fn = None
    if args.dry_run and args.vector:
        embed_fn = vector.offline_embed_fn
        print("（dry-run + 向量模式：使用离线向量桩，不加载真实 embedding 模型）")
    try:
        chunks = service.load_material(args.material)

        if args.agent:
            question = (args.question or args.topic or "").strip()
            if not question:
                raise ExamRAGError("Agent 模式请提供问题，例如：--agent -q '重测信度是什么'")
            _run_agent_cli(question, chunks, args.top_k, ask_fn, args.dry_run,
                           args.semantic, args.vector, embed_fn)
        elif args.exam is not None:
            topic = (args.exam or args.topic or args.question or "").strip()
            if not topic:
                raise ExamRAGError("请提供出题主题，例如：--exam 信度")
            _run_exam(topic, chunks, args.top_k, ask_fn, args.dry_run,
                      args.semantic, args.vector, embed_fn)
        elif args.question:
            _run_question(args.question, chunks, args.top_k, ask_fn, args.dry_run,
                          args.semantic, args.vector, embed_fn)
        elif args.topic:
            _run_question(args.topic, chunks, args.top_k, ask_fn, args.dry_run,
                          args.semantic, args.vector, embed_fn)
        else:
            _repl(chunks, args.top_k, ask_fn, args.dry_run,
                  args.semantic, args.vector, embed_fn)
    except (ExamRAGError, FileNotFoundError) as exc:
        print("错误：" + str(exc))
        return 1
    except KeyboardInterrupt:
        print("\n已中断。")
        return 130
    return 0
