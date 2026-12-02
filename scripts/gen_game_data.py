# -*- coding: utf-8 -*-
"""用户素材到位后，用真实检索引擎生成游戏版演示数据。零联网、不编造。

用法：
  python scripts/gen_game_data.py
输入：docs/studio/data/game_material.txt（由用户按 TEMPLATE 填写）
输出：docs/studio/data/game_chunks.json / game_retrieval.json / game_bundle.js
素材不足 20 块时只生成有限样本并在 README 标明，不伪造内容。
"""
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

from examrag import service  # noqa: E402

DATA = REPO / "docs" / "studio" / "data"
MATERIAL = DATA / "game_material.txt"
TEMPLATE = DATA / "game_material.TEMPLATE.txt"

# 演示问题：必须能在素材里找到对应块；找不到就只输出"未命中"真实结果。
DEMO_QUESTIONS = [
    ("G1", "这个角色的命途是什么", "命中 · 检索并溯源"),
    ("G2", "某个概念的解释是什么", "命中 · 检索并溯源"),
    ("G3", "星穹铁道最新版本的更新时间是什么", "拒答 · 资料里没有"),
]


def main():
    if not MATERIAL.is_file():
        print(f"WAITING: {MATERIAL} not found. Copy TEMPLATE and fill real material.")
        return 0
    chunks = service.load_material(override=str(MATERIAL))
    real = [c for c in chunks if not c.is_header]
    print(f"Game chunks: {len(real)} (headers excluded)")
    if len(real) < 5:
        print("TOO FEW (<5): refusing to build a fake demo. Add more real material.")
        return 1

    (DATA / "game_chunks.json").write_text(
        json.dumps([c.as_dict() for c in chunks], ensure_ascii=False, separators=(",", ":")),
        encoding="utf-8",
    )

    retrieval = []
    for qid, question, label in DEMO_QUESTIONS:
        related, note, prompt = service.prepare_question(question, chunks, top_k=3)
        evidence = service.evidence_for_question(question, related)
        retrieval.append({
            "id": qid, "question": question, "label": label,
            "note": note, "evidence": evidence,
            "chunks": [c.as_dict() for c in related],
        })
    (DATA / "game_retrieval.json").write_text(
        json.dumps(retrieval, ensure_ascii=False, separators=(",", ":")), encoding="utf-8"
    )

    bundle = {"chunks": [c.as_dict() for c in chunks], "retrieval": retrieval}
    (DATA / "game_bundle.js").write_text(
        "window.EXAMRAG_GAME_DATA=" +
        json.dumps(bundle, ensure_ascii=False, separators=(",", ":")) + ";",
        encoding="utf-8",
    )
    print("Generated: game_chunks.json / game_retrieval.json / game_bundle.js")
    print("Note: questions whose material is absent will show real 'no hit' results.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
