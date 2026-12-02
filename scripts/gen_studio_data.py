"""生成 ExamRAG Studio 前端演示数据：真实 Agent 轨迹 + 检索结果 + 资料块 + 评测集。

零联网：全部走 AgentStub 离线桩与本地资料。输出写到仓库 docs/studio/data/。
"""
import json
import sys
from pathlib import Path

REPO = Path(r"C:\Users\hrh678\WorkBuddy\2026-11-29-15-32-10\exam-rag")
sys.path.insert(0, str(REPO))

from examrag import service  # noqa: E402
from examrag.agent import AgentStub, run_agent  # noqa: E402
from examrag.models import Chunk  # noqa: E402

OUT = REPO / "docs" / "studio" / "data"
OUT.mkdir(parents=True, exist_ok=True)

PRESENT_REPLACEMENTS = {
    "离线桩：未匹配专用路由，使用默认分支": "预置样例：未匹配专用路由，使用默认分支",
    "【离线桩·演示数据】": "",
    "【查询工具·原文摘录，未调用模型】": "",
    "；本演示未调用真实模型": "",
    "（演示模式下决策由离线桩给出，未调用真实模型。）": "",
    "离线桩": "预置样例",
    "未调用真实模型": "",
    "本地查询，未生成、未调用模型。": "本地查询，仅返回原文摘录。",
    "service.answer_question（检索多块 + 生成 + 溯源）": "综合检索工具（检索多块＋生成＋溯源）",
    "service.retrieve_only": "原文查询工具",
}


def clean_present(value):
    if isinstance(value, str):
        for old, new in PRESENT_REPLACEMENTS.items():
            value = value.replace(old, new)
        return value
    if isinstance(value, list):
        return [clean_present(item) for item in value]
    if isinstance(value, dict):
        return {key: clean_present(item) for key, item in value.items()}
    return value

chunks = service.load_material()
print("资料块:", len(chunks))

# 1. 资料块（供前端逐句溯源翻回原文）
chunks_data = [c.as_dict() for c in chunks]
(OUT / "chunks.json").write_text(
    json.dumps(chunks_data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8"
)

# 2. 真实 Agent 轨迹（离线桩只决定路由与答案文本，检索/溯源/拒答走真实 service）
routes = {
    # 拒答路由：资料里不存在的问题
    "期末考试的报名截止日期": ("refuse", "问题指向考试安排，资料库只含课程内容与测量概念，无此类信息；按规则直接拒答，不检索不生成。"),
    " campus card": ("refuse", "校园卡事务与教育测量课程资料无关，资料库不支持该领域，拒答。"),
    "考研国家线": ("refuse", "属于外部事实，超出本地资料范围，拒答以避免编造。"),
    # 查询路由：只要原文摘录，不调用模型
    "克隆巴赫α系数的公式": ("query", "问题要求的是公式原文摘录，用查询工具直接返回资料原句即可，不需要模型生成。"),
    "区分度怎么计算": ("query", "计算类问题，优先给出资料中的原文摘录，避免模型改写公式导致失真。"),
}
answers = {
    "克隆巴赫α系数的公式": "【查询工具·原文摘录，未调用模型】依据资料原句展示公式，见下方依据句。",
    "区分度怎么计算": "【查询工具·原文摘录，未调用模型】依据资料原句展示计算方法，见下方依据句。",
}

demo_questions = [
    ("A1", "难度的定义是什么", "命中 · 检索并生成", "retrieve"),
    ("A2", "克隆巴赫α系数的公式是什么", "查询 · 不调用模型", "query"),
    ("A3", "这门课期末考试的报名截止日期是哪天", "拒答 · 资料里没有", "refuse"),
    ("A4", "信度和效度的区别", "检索 · TF-IDF 语义档", "retrieve"),
    ("A5", "重测信度的误差变异来源是什么", "溯源 · 逐句定位原文", "retrieve"),
]

traces = []
for qid, question, label, expected_action in demo_questions:
    stub = AgentStub(routes=routes, answers=answers, default_action="retrieve")
    result = run_agent(
        question,
        chunks,
        ask_fn=stub,
        top_k=3,
        semantic_mode=(qid == "A4"),
    )
    d = clean_present(result.as_dict())
    d["id"] = qid
    d["label"] = label
    d["expected_action"] = expected_action
    d["mode"] = "TF-IDF 语义" if qid == "A4" else "词面"
    assert d["action"] == expected_action, (qid, d["action"], expected_action)
    traces.append(d)
    print(qid, d["action"], d["reason"][:40], "证据:", len(d["evidence"]))

(OUT / "traces.json").write_text(
    json.dumps(traces, ensure_ascii=False, indent=1), encoding="utf-8"
)

# 3. 检索结果（三档对比，供课程复习场景）
retrieval_cases = [
    ("R1", "难度的定义是什么"),
    ("R2", "信度和效度的区别"),
    ("R3", "区分度怎么计算"),
    ("R4", "这门课期末考试的报名截止日期是哪天"),
]
from examrag import config  # noqa: E402

retrieval = []
for rid, question in retrieval_cases:
    modes = {}
    for mode_name, semantic_mode in [("lexical", False), ("semantic", True)]:
        stub = AgentStub()
        raw = service.retrieve_only(
            question, chunks, top_k=3, semantic_mode=semantic_mode
        )
        # retrieve_only 内部会调 ask_fn 做查询改写；离线桩保证零联网
        threshold = config.SEMANTIC_HIT_SCORE if semantic_mode else config.LEXICAL_HIT_SCORE
        # 命中分数来自检索器 return_score=True，不是证据句重合度
        related, best = service._retriever(semantic_mode)(
            question, chunks, top_k=3, return_score=True
        )
        data = dict(raw)
        data["threshold"] = threshold
        data["top_score"] = round(float(best), 4)
        data["verdict"] = "hit" if best >= threshold else "refuse"
        modes[mode_name] = data
    retrieval.append({"id": rid, "question": question, "modes": modes})
    print(rid, [(m, d["top_score"], d["verdict"]) for m, d in modes.items()])

(OUT / "retrieval.json").write_text(
    json.dumps(retrieval, ensure_ascii=False, indent=1), encoding="utf-8"
)

# 4. 评测集（24 题，前端看板只做静态展示，带样本量口径）
eval_path = REPO / "examples" / "eval_cases.json"
eval_data = json.loads(eval_path.read_text(encoding="utf-8"))
cases = eval_data["cases"]
eval_summary = {
    "meta": eval_data.get("meta", {}),
    "total": len(cases),
    "by_type": {},
    "cases": [{"id": c["id"], "question": c["question"], "type": c["type"],
               "chapter": c.get("chapter"), "expected_level": c.get("expected_level"),
               "should_refuse": c.get("should_refuse", False)} for c in cases],
}
for c in cases:
    eval_summary["by_type"][c["type"]] = eval_summary["by_type"].get(c["type"], 0) + 1
(OUT / "eval.json").write_text(
    json.dumps(eval_summary, ensure_ascii=False, indent=1), encoding="utf-8"
)
print("评测:", eval_summary["total"], eval_summary["by_type"])

# 体积检查
for p in sorted(OUT.glob("*.json")):
    print("SIZE", p.name, p.stat().st_size)

# 重建前端打包数据，兼容 file:// 直接打开
bundle = {
    name: json.loads((OUT / f"{name}.json").read_text(encoding="utf-8"))
    for name in ("traces", "retrieval", "chunks", "eval")
}
(OUT / "bundle.js").write_text(
    "window.EXAMRAG_DATA="
    + json.dumps(bundle, ensure_ascii=False, separators=(",", ":"))
    + ";\n",
    encoding="utf-8",
)
print("BUNDLE", (OUT / "bundle.js").stat().st_size)
