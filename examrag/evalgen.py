"""四维评测扩展：命中 / 拒答 / 溯源 / 出题。

设计约束：
- 纯标准库；不改动既有 evaluate.py 的旧指标与输出字段；
- 通过 ask_fn 注入真实模型或确定性桩，两种分支共用同一套统计口径；
- 桩函数只评「检索 → 拒答判定 → 依据标注契约」，绝不冒充语言质量评测。
"""

import json
import re
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Sequence, Tuple

from . import config, retrieval, semantic, service, vector
from .llm import ask as default_ask
from .models import Chunk

AskFn = Callable[[str], str]
TAG_PATTERN = re.compile(r"【([^】]+)】")
REFUSAL = "资料中未提及"


def _mode_retriever(mode: str, embed_fn=None):
    if mode == "lexical":
        return retrieval.retrieve
    if mode == "semantic":
        return semantic.semantic_retrieve
    if mode == "vector":
        return vector.retriever(embed_fn=embed_fn)
    raise ValueError("未知检索模式：" + mode)


def _threshold(mode: str) -> float:
    if mode == "semantic":
        return config.SEMANTIC_HIT_SCORE
    if mode == "vector":
        return config.VECTOR_HIT_SCORE
    return config.LEXICAL_HIT_SCORE


def make_stub_ask(
    related: Sequence[Chunk], best_score: float, threshold: float
) -> AskFn:
    """确定性桩：策略层提问返回空串避免改写；最终回答只给模板，不造句。"""
    chunks = list(related)
    top = chunks[0] if chunks else None

    def stub(prompt: str) -> str:
        if prompt.startswith("从下面的提问里提取") or prompt.startswith("下面是一份课程资料的块标题列表"):
            return ""
        if best_score < threshold or top is None:
            return REFUSAL
        tag = top.tag or top.text[:12]
        return "结论：" + tag + "。依据【" + tag + "】。"

    return stub


def _rank(expected: Sequence[str], retrieved: Sequence[str]) -> int:
    expected_set = set(expected)
    for index, tag in enumerate(retrieved, 1):
        if tag in expected_set:
            return index
    return 0


def _refused(answer: str) -> bool:
    return REFUSAL in (answer or "")


def _evidence_tag_ok(answer: str, expected: Sequence[str], retrieved: Sequence[str]) -> bool:
    tags = set(TAG_PATTERN.findall(answer or ""))
    if not tags:
        return False
    candidates = set(expected) | set(retrieved)
    return any(tag in candidates for tag in tags)


def _evidence_sentence_ok(case: dict, evidence: Sequence[dict]) -> bool:
    keywords = case.get("evidence_keywords") or []
    if not keywords:
        return bool(evidence)
    joined = " ".join(item.get("sentence", "") for item in evidence)
    return any(str(word) in joined for word in keywords)


def run_extended(
    mode: str = "lexical",
    cases_path: Optional[str] = None,
    chunks: Optional[Sequence[Chunk]] = None,
    ask_fn: Optional[AskFn] = None,
    embed_fn=None,
    top_k: int = 3,
) -> Tuple[Dict[str, Any], List[dict]]:
    """跑 24 题四维评测，返回 (汇总指标, 逐条明细)。

    ask_fn 为 None 时自动用确定性桩（离线分支）；传入真实函数即真实分支。
    """
    if top_k < 1:
        raise ValueError("top_k 必须大于等于 1。")
    blocks = list(chunks) if chunks is not None else service.load_material()
    target = Path(cases_path) if cases_path else config.ROOT / "examples" / "eval_cases.json"
    data = json.loads(target.read_text(encoding="utf-8"))
    cases = data.get("cases") if isinstance(data, dict) else None
    if not cases:
        raise ValueError("评测集为空或格式不正确。")

    do_retrieve = _mode_retriever(mode, embed_fn)
    threshold = _threshold(mode)
    real_ask = ask_fn or default_ask
    details: List[dict] = []

    for case in cases:
        question = case["question"]
        case_type = case.get("type", "hit")
        expected = list(case.get("expected") or [])
        should_refuse = bool(case.get("should_refuse", False))
        _, best = do_retrieve(question, blocks, top_k=top_k, return_score=True)
        # 策略层统一用空桩：固定检索输入，避免查询改写把两种分支拉到不同上下文。
        strategy_stub = make_stub_ask([], best, threshold)

        if case_type == "exam":
            related, levels, prompt = service.prepare_exam(
                question, blocks, top_k=top_k,
                semantic_mode=(mode == "semantic"), vector_mode=(mode == "vector"),
                embed_fn=embed_fn,
            )
            # 出题是生成任务，不走拒答判定；桩函数阈值设为 -1 使其恒定输出模板。
            answer = (real_ask if ask_fn is not None else make_stub_ask(related, best, -1.0))(prompt)
            evidence = service.evidence_for_question(question, related)
            retrieved = [c.tag for c in related]
            expected_level = case.get("expected_level") or ""
            level_ok = bool(expected_level) and expected_level in levels.split("、")
            detail = {
                "id": case.get("id", ""), "type": case_type, "question": question,
                "expected": expected, "retrieved": retrieved, "rank": _rank(expected, retrieved),
                "answer": answer, "note": "", "levels": levels,
                "best_score": round(best, 4), "should_refuse": False,
                "refused": _refused(answer), "refusal_correct": None,
                "evidence": evidence, "evidence_tag_ok": None,
                "evidence_sentence_ok": None, "level_ok": level_ok,
            }
        else:
            related, note, prompt = service.prepare_question(
                question, blocks, top_k=top_k, ask_fn=strategy_stub,
                semantic_mode=(mode == "semantic"), vector_mode=(mode == "vector"),
                embed_fn=embed_fn,
            )
            answer = (real_ask if ask_fn is not None else make_stub_ask(related, best, threshold))(prompt)
            evidence = service.evidence_for_question(question, related)
            retrieved = [c.tag for c in related]
            refused = _refused(answer)
            detail = {
                "id": case.get("id", ""), "type": case_type, "question": question,
                "expected": expected, "retrieved": retrieved, "rank": _rank(expected, retrieved),
                "answer": answer, "note": note or "", "levels": "",
                "best_score": round(best, 4), "should_refuse": should_refuse,
                "refused": refused,
                "refusal_correct": (refused == should_refuse),
                "evidence": evidence,
                "evidence_tag_ok": _evidence_tag_ok(answer, expected, retrieved),
                "evidence_sentence_ok": _evidence_sentence_ok(case, evidence),
                "level_ok": None,
            }
        details.append(detail)

    summary = summarize_extended(details)
    summary["mode"] = mode
    return summary, details


def summarize_extended(details: Sequence[dict]) -> Dict[str, Any]:
    """按题型分组算指标；分母为 0 时记 0，并在报告里标明样本量。"""
    def subset(kind: str) -> List[dict]:
        return [d for d in details if d.get("type") == kind]

    hits = subset("hit")
    refusals = subset("refuse")
    traces = subset("trace")
    exams = subset("exam")
    non_refuse = [d for d in details if d.get("type") != "refuse"]

    def ratio(num: int, den: int) -> float:
        return round(num / den, 3) if den else 0.0

    hit1 = sum(1 for d in hits if d["rank"] == 1)
    hit3 = sum(1 for d in hits if 0 < d["rank"] <= 3)
    mrr = sum(1.0 / d["rank"] for d in hits if d["rank"]) / len(hits) if hits else 0.0
    return {
        "mode": details[0].get("mode", "") if details else "",
        "cases": len(details),
        "counts": {"hit": len(hits), "refuse": len(refusals), "trace": len(traces), "exam": len(exams)},
        "hit@1": ratio(hit1, len(hits)),
        "hit@3": ratio(hit3, len(hits)),
        "mrr": round(mrr, 3),
        "refusal_accuracy": ratio(sum(1 for d in refusals if d["refusal_correct"]), len(refusals)),
        "false_refusal_rate": ratio(sum(1 for d in non_refuse if d["refused"]), len(non_refuse)),
        "evidence_tag_rate": ratio(sum(1 for d in traces if d["evidence_tag_ok"]), len(traces)),
        "evidence_sentence_rate": ratio(sum(1 for d in traces if d["evidence_sentence_ok"]), len(traces)),
        "exam_level_rate": ratio(sum(1 for d in exams if d["level_ok"]), len(exams)),
    }


def write_run_log(path: str, details: Sequence[dict], summary: Dict[str, Any], branch: str) -> None:
    """写逐条原始记录；失败用例不删，密钥不写。"""
    lines = [
        "# 四维评测逐条运行记录",
        "",
        "分支：%s ｜ 用例数：%d ｜ 口径：自制小样本，不外推为成功率" % (branch, len(details)),
        "汇总：" + json.dumps(summary, ensure_ascii=False, sort_keys=True),
        "",
    ]
    for item in details:
        lines.append("## %s [%s] %s" % (
            item.get("id", ""), item.get("type", ""), item.get("question", "")
        ))
        lines.append("- 期望块：" + ("、".join(item["expected"]) or "（无）"))
        lines.append("- 实际检索：" + ("、".join(item["retrieved"]) or "（无）"))
        lines.append("- 命中排名：%s ｜ 检索分：%s" % (item.get("rank"), item.get("best_score")))
        lines.append("- 是否拒答：%s ｜ 应否拒答：%s" % (item.get("refused"), item.get("should_refuse")))
        lines.append("- 依据句：" + ("；".join(e.get("sentence", "") for e in item.get("evidence", [])) or "（无）"))
        lines.append("- 原始回答：")
        lines.append("  " + (item.get("answer") or "").replace("\n", "\n  "))
        lines.append("")
    Path(path).write_text("\n".join(lines), encoding="utf-8")
