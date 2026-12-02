# ExamRAG — A RAG + Evaluation AI Application, grown from course review

[![tests](https://github.com/huiren789/exam-rag/actions/workflows/tests.yml/badge.svg)](https://github.com/huiren789/exam-rag/actions/workflows/tests.yml)
![Python 3.8+](https://img.shields.io/badge/Python-3.8%2B-blue)
![MIT](https://img.shields.io/badge/license-MIT-green)
[![Live demo](https://img.shields.io/badge/demo-live-green)](https://examrag-demo.app.workbuddy.host/?sharecode=YTW7YFIS3R)

<div align="center">

<img src="assets/demo.png" alt="ExamRAG demo: ask, retrieve, cite" width="880">

**A RAG + evaluation AI application — with a reusable, portable backbone**

It started as a course reviewer: local retrieval, sentence-level citations, and explicit refusal when the material doesn't cover a question. A **24-case four-dimension evaluation** (hit / refusal / trace / exam generation) pins the behavior to reproducible data. The same backbone ports to three role scenarios: **knowledge-base QA / Agent evaluation / bad-case attribution** — each labeled as current capability / portable practice / future work, without overclaiming.

[Studio interactive demo (static)](https://huiren789.github.io/exam-rag/studio/) · [Live demo (no API key)](https://examrag-demo.app.workbuddy.host/?sharecode=YTW7YFIS3R) ·
[**Migration guide (three role scenarios)**](MIGRATION.md) ·
[The problem](#the-problem) ·
[Portability](#portability-one-backbone-three-scenarios) ·
[Use your own course in 30 seconds](#use-your-own-course-in-30-seconds)

</div>

**Language**: [中文](README.md) · **English** · [日本語](README_ja.md) · [한국어](README_ko.md) · [Español](README_es.md)

> The bundled *Educational Measurement* text is a sample. Replace `data/material.txt` and the same pipeline works for any course. Core retrieval needs only the Python standard library. **Honest facts:** **107 offline tests**, **24-case four-dimension evaluation + 6 real spot checks**, latest release **v0.8.0**. The evaluation is **retrieval-layer and small-sample** — not an Agent evaluation platform, and not a success-rate estimate.

## The problem

Ask a model straight away and the answer reads well but has no traceable source. Read the textbook yourself and you spend the time hunting for the right paragraph.

ExamRAG keeps the "find the material" step on your machine. Retrieval is offline and visible; only the selected chunks go to the model. The prompt requires the model to use only those chunks, name the source at the end, and answer "not mentioned in the material" when the data doesn't cover the question.

## Portability: one backbone, three scenarios

| Scenario | Current capability (verifiable here) | Portable practice (follow [MIGRATION.md](MIGRATION.md); not a shipped feature) | Future work (not implemented — do not claim) |
| --- | --- | --- | --- |
| **Knowledge-base QA** | Three retrievers behind one `retrieve_fn` contract; sentence-level evidence; explicit refusal; `data/material.txt` is replaceable | Swap corpus and tag scheme, reuse `service.prepare_question` and the evidence chain; thresholds live in `examrag/config.py` | Multi-turn context, permission / tenant isolation, incremental indexing |
| **Agent evaluation** | 24-case four-dimension suite `examples/eval_cases.json`; `evalgen.run_extended` with an `ask_fn` injection point and a deterministic stub; per-case logs | Reframe `question → expected` as "task → expected behavior", inject your own Agent callable, reuse the four dimensions and log format | Multi-step Agent trajectory / tool-call evaluation — **not implemented**; this project evaluates the retrieve → refuse → cite chain |
| **Bad-case attribution** | `examples/eval_run_offline.txt` / `eval_run_real.txt` record rank, retrieval score, refusal decision and evidence sentences; failing cases are kept | Manual four-layer triage from the log: rank / low score → retrieval; `refused` vs `should_refuse` mismatch → decision; missing evidence → citation; poor answer only → generation | Automated attribution / dashboard — **no dedicated tool exists**; manual log reading only |

## Use your own course in 30 seconds

The included material is just an example. Your notes need to be plain text with the tags the parser recognizes. Keep the tag names in Chinese:

```text
【掌握·Concept name】One idea per paragraph.
【理解·Another concept】...
【了解·A third concept】...
```

The three tags — 掌握 / 理解 / 了解 (mastered / understood / familiar) — set how heavily each chunk is weighted when generating questions. Then:

```bash
python -m examrag -q "your question" --material my.txt
```

Or set `EXAMRAG_MATERIAL=my.txt` once instead of passing the flag each time. Swap the file and everything downstream keeps working: retrieval, citations, weighted question generation, the Web UI. The tool isn't tied to one course. See [Material format](#material-format) for the details.

## Features

- **Local lexical retrieval**: bigram counts, title boost, lower weight for table-of-contents and summary blocks. Python standard library only.
- **TF-IDF retrieval**: `--semantic`, also offline and dependency-free.
- **Vector retrieval**: `--vector`, with cached embeddings. Install `pip install -e ".[vector]"` and download a model on first use.
- **Sentence-level evidence**: results name the matched source sentences and their lexical overlap. In the Web UI, clicking a source or evidence line highlights the corresponding chunk in the results.
- **Weighted question generation**: 掌握 chunks at ×3, 理解 at ×2, 了解 at ×1.
- **Query rewriting, key-point summaries, split-concept retrieval**: all run through one `retrieve_fn` contract, so every retrieval mode gets them.
- **Offline dry-run**: `--dry-run` prints the retrieval results and the assembled prompt without a network call or API key. `--vector` still works offline with a deterministic stub.
- **Web UI and FastAPI**: three tabs (ask / quiz / retrieve-only) and five endpoints with auto-generated Swagger docs; optional token auth (Bearer / X-API-Key) and per-IP rate limiting when exposed.
- **Material import**: `--import` accepts PDF / Word / TXT and produces a draft requiring manual tag review (optional dependency).
- **107 offline tests**, CI on Python 3.8 / 3.11 / 3.13, plus ruff linting.

## Quick start

```bash
git clone https://github.com/huiren789/exam-rag.git
cd exam-rag
python -m examrag -q "What is difficulty?" --dry-run   # offline, no key
python -m examrag                                       # interactive mode
```

To call a real model, copy `.env.example` to `.env` and set `SILICONFLOW_API_KEY`. Any OpenAI-compatible endpoint works through `EXAMRAG_BASE_URL`. The [live demo](https://examrag-demo.app.workbuddy.host/?sharecode=YTW7YFIS3R) uses WorkBuddy Cloud for generation, so no key is needed there; retrieval and citation still come from the local backend.

## Evaluation

`examples/eval_cases.json` holds a **24-case four-dimension suite**: 10 hit, 6 refusal, 4 trace, 4 exam-generation cases, with expected blocks, refusal flags and evidence keywords.

```bash
python -m examrag.evaluate --mode lexical --extended --ask offline --json
```

The four dimensions are: **hit** (expected block retrieved), **refusal** (correctly declines out-of-scope questions), **trace** (evidence sentence points back to the source), **exam** (generated questions favor 掌握-level blocks). A separate 6-case real-key spot check is in `examples/eval_cases_real6.json`; per-case runs are recorded in `examples/eval_run_offline.txt` and `examples/eval_run_real.txt`.

The older 9-case set is a **legacy baseline only** (not the current metric):

| Mode | hit@1 | hit@3 | MRR |
| --- | --- | --- | --- |
| Lexical (default) | 0.778 | 0.889 | 0.815 |
| TF-IDF | 0.556 | 1.000 | 0.741 |

These are regression numbers on small self-built samples. They say nothing about how often the tool is right during real revision, and are not success-rate estimates. This is **retrieval-layer evaluation, not Agent evaluation**; see [MIGRATION.md](MIGRATION.md) for the honest boundary on each scenario.

## Material format

Write one concept per paragraph and mark each block with 掌握 / 理解 / 了解. The bundled *Educational Measurement* material has **112 tagged blocks plus 6 heading lines**, covering chapters 1, 2, 4, 5, 6 and 7, plus end-of-chapter summaries and exercises. Chapter 3 has no body blocks in the source material; that gap is stated as-is and has not been filled artificially.

## Known limitations

- Default retrieval matches words. TF-IDF helps with different phrasing; embeddings are needed for synonym-level recall.
- Evidence sentences are split on Chinese punctuation. Very long or cross-sentence claims may be located imprecisely.
- No conversation history; each question is retrieved independently. No permission / tenant isolation and no incremental indexing.
- PDF / Word / TXT import generates a draft only — tags must be reviewed by hand before merging.
- The HTTP API binds to 127.0.0.1 by default; token auth and per-IP rate limiting are available before exposing it.
- Real-key calls were verified on 2026-11-29; see `examples/real_run.txt`.
- **The evaluation is retrieval-layer.** No multi-step Agent trajectory / tool-call evaluation and no automated bad-case attribution tool exist yet.
- Don't put API keys in material files. Untrusted material can carry prompt injection.

## Docs

[Migration guide](MIGRATION.md) · [中文完整文档](README.md) · [Architecture decisions](docs/adr) · [Contributing](CONTRIBUTING.md) · [Changelog](CHANGELOG.md)
