"""单步 Agent 决策层：让程序自己决定调「检索／查询／拒答」中的哪一个。

本层只负责"决定调哪个工具"以及组装可核对的轨迹；工具本身复用 service 层
已有的 answer_question / retrieve_only，不改变检索算法。

模型调用一律经 ask_fn 注入：测试与演示传离线桩，生产入口才传 llm.ask。
决策与回答共用同一个 ask_fn，用 DECISION_MARKER 区分两类调用。
"""

import json
from dataclasses import dataclass, field
from enum import Enum
from typing import Callable, List, Optional, Sequence

from . import service
from .llm import ask as default_ask
from .models import Chunk, tags_of

AskFn = Callable[[str], str]

DECISION_MARKER = "<<ROUTE:1>>"

DECISION_PROMPT = (
    DECISION_MARKER + "\n"
    "你是 ExamRAG 的路由分类器。只输出一个 JSON 对象，不要输出其他文字：\n"
    '{"action":"retrieve|query|refuse","reason":"一句中文理由"}\n'
    "判断口径（只依据给定资料范围）：\n"
    "1) 需综合多块资料解释、要用模型组织语言并注明依据 -> retrieve；\n"
    "2) 只需从资料直接取一个明确定义/公式/原句，不需生成 -> query；\n"
    "3) 明显超出资料范围（实时信息、课程外事实、主观建议） -> refuse。\n"
    "资料可用标签：%(catalog)s\n问题：%(question)s\n"
)

REFUSE_ANSWER = (
    "资料中未提及。这个问题超出本资料库范围，我不编造答案。"
    "（演示模式下决策由离线桩给出，未调用真实模型。）"
)

TOOL_NAMES = {
    "retrieve": "service.answer_question（检索多块 + 生成 + 溯源）",
    "query": "service.retrieve_only（本地查询，不调用模型）",
    "refuse": "none（不检索、不生成）",
}


class Action(str, Enum):
    """三条互斥分支。继承 str 便于直接 JSON 序列化与比较。"""

    RETRIEVE = "retrieve"
    QUERY = "query"
    REFUSE = "refuse"


@dataclass(frozen=True)
class AgentTrace:
    """可展示、可核对的决策轨迹。"""

    action: Action
    reason: str
    decision_raw: str
    tool: str
    steps: List[str] = field(default_factory=list)

    def as_dict(self) -> dict:
        return {
            "action": self.action.value,
            "reason": self.reason,
            "decision_raw": self.decision_raw,
            "tool": self.tool,
            "steps": list(self.steps),
        }


@dataclass(frozen=True)
class AgentResult:
    question: str
    action: Action
    reason: str
    trace: AgentTrace
    answer: str
    note: Optional[str] = None
    sources: List[str] = field(default_factory=list)
    chunks: List[dict] = field(default_factory=list)
    evidence: List[dict] = field(default_factory=list)

    def as_dict(self) -> dict:
        return {
            "question": self.question,
            "action": self.action.value,
            "reason": self.reason,
            "trace": self.trace.as_dict(),
            "answer": self.answer,
            "note": self.note,
            "sources": list(self.sources),
            "chunks": list(self.chunks),
            "evidence": list(self.evidence),
        }


def catalog_of(chunks: Sequence[Chunk]) -> str:
    """给决策器的资料目录：只给标签，不塞全文，避免提示词膨胀。"""
    return tags_of(chunks) if chunks else "（空资料库）"


class AgentStub:
    """通用离线桩：决策调用返回 JSON，回答调用返回固定文本，并统计调用次数。

    路由与答案是调用方给的数据，本类不内置任何题目或"标准答案"，
    因此既能用于测试断言，也能用于零花费的浏览器演示。
    """

    def __init__(
        self,
        routes: Optional[dict] = None,
        answers: Optional[dict] = None,
        default_action: str = "retrieve",
        default_answer: str = "【离线桩·演示数据】依据资料作答；本演示未调用真实模型，详见下方依据句。",
    ) -> None:
        self.routes = routes or {}
        self.answers = answers or {}
        self.default_action = default_action
        self.default_answer = default_answer
        self.calls = {"decide": 0, "answer": 0}

    def __call__(self, prompt: str) -> str:
        if DECISION_MARKER in prompt:
            self.calls["decide"] += 1
            for keyword, (action, reason) in self.routes.items():
                if keyword in prompt:
                    return json.dumps(
                        {"action": action, "reason": reason}, ensure_ascii=False
                    )
            return json.dumps(
                {"action": self.default_action, "reason": "离线桩：未匹配专用路由，使用默认分支"},
                ensure_ascii=False,
            )
        self.calls["answer"] += 1
        for keyword, answer in self.answers.items():
            if keyword in prompt:
                return answer
        return self.default_answer


def decide(
    question: str,
    *,
    ask_fn: AskFn,
    catalog: str = "",
    fallback: Action = Action.RETRIEVE,
) -> AgentTrace:
    """调用注入的 ask_fn 做三选一决策；任何异常都保守回退并留痕。"""
    raw = ""
    try:
        prompt = DECISION_PROMPT % {"catalog": catalog, "question": question}
        raw = (ask_fn(prompt) or "").strip()
        data = json.loads(raw)
        action = Action(str(data["action"]).strip().lower())
        reason = str(data.get("reason", "")).strip() or "（未提供理由）"
    except Exception as exc:
        action = fallback
        reason = "决策输出不可用（%s），保守回退到检索，已在轨迹标注。" % type(exc).__name__

    return AgentTrace(
        action=action,
        reason=reason,
        decision_raw=raw,
        tool=TOOL_NAMES[action.value],
        steps=["decide", "route:" + action.value],
    )


def run_agent(
    question: str,
    chunks: Sequence[Chunk],
    *,
    ask_fn: Optional[AskFn] = None,
    top_k: int = 3,
    semantic_mode: bool = False,
    vector_mode: bool = False,
    embed_fn=None,
) -> AgentResult:
    """问题 -> 决策 -> 调一个工具 -> 答案与溯源。全程可用离线桩，零联网。"""
    ask = ask_fn or default_ask
    trace = decide(question, ask_fn=ask, catalog=catalog_of(chunks))

    if trace.action is Action.REFUSE:
        trace.steps.append("refuse")
        return AgentResult(question, trace.action, trace.reason, trace, REFUSE_ANSWER)

    common = {
        "top_k": top_k,
        "semantic_mode": semantic_mode,
        "vector_mode": vector_mode,
        "embed_fn": embed_fn,
    }

    if trace.action is Action.QUERY:
        trace.steps.append("retrieve_only")
        data = service.retrieve_only(question, chunks, **common)
        lines = ["【查询工具·原文摘录，未调用模型】"]
        for item in data["evidence"][:2]:
            lines.append("· %s：%s" % (item["tag"], item["sentence"]))
        trace.steps.append("evidence_for_question")
        return AgentResult(
            question, trace.action, trace.reason, trace, "\n".join(lines),
            note="本地查询，未生成、未调用模型。",
            sources=data["sources"], chunks=data["chunks"], evidence=data["evidence"],
        )

    trace.steps.extend(["prepare_question", "ask_fn", "evidence_for_question"])
    data = service.answer_question(question, chunks, ask_fn=ask, **common)
    return AgentResult(
        question, trace.action, trace.reason, trace, data["answer"],
        note=data.get("note"), sources=data["sources"],
        chunks=data["chunks"], evidence=data["evidence"],
    )
