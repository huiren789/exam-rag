# ExamRAG — A RAG + Evaluation AI Application

[![tests](https://github.com/huiren789/exam-rag/actions/workflows/tests.yml/badge.svg)](https://github.com/huiren789/exam-rag/actions/workflows/tests.yml)
![Python 3.8+](https://img.shields.io/badge/Python-3.8%2B-blue)
![MIT](https://img.shields.io/badge/license-MIT-green)
[![Live demo](https://img.shields.io/badge/demo-live-green)](https://examrag-demo.app.workbuddy.host/?sharecode=YTW7YFIS3R)

<div align="center">

<img src="assets/demo.png" alt="ExamRAG demo: ask, retrieve, cite" width="880">

**A reusable RAG backbone, backed by reproducible evaluation**

Local retrieval, sentence-level citations, and explicit refusal when the material doesn't cover a question. A **24-case four-dimension evaluation** (hit / refusal / trace / exam generation) pins the behavior to reproducible data. The same backbone ports to **knowledge-base QA / Agent evaluation / bad-case attribution**.

[▶ 2-minute Agent decision walkthrough](assets/demo-walkthrough.webm) — question in → Agent decision → tool call → answer with citations.

[Studio interactive demo (static)](https://huiren789.github.io/exam-rag/studio/) · [Live demo (no API key)](https://examrag-demo.app.workbuddy.host/?sharecode=YTW7YFIS3R) ·
[**Migration guide (three role scenarios)**](MIGRATION.md) ·
[The problem](#the-problem) ·
[Use your own course in 30 seconds](#use-your-own-course-in-30-seconds)

</div>

**Language**: [中文](README.md) · **English** · [日本語](README_ja.md) · [한국어](README_ko.md) · [Español](README_es.md)

> **Portability at a glance**: the left column lists implemented capabilities verifiable in this repository; the right column lists migration steps in the [migration guide](MIGRATION.md). Evaluation covers the retrieve → refuse → trace chain. Multi-step Agent trajectory evaluation and automated bad-case attribution are on the [Roadmap](#roadmap).

| Scenario | Implemented capability (verifiable here) | Migration path (see [MIGRATION.md](MIGRATION.md)) |
| --- | --- | --- |
| **Knowledge-base QA** | Three retrievers behind one `retrieve_fn` contract; sentence-level evidence; explicit refusal; `data/material.txt` is replaceable | Swap corpus and tag scheme, reuse `service.prepare_question` and the evidence chain; thresholds live in `examrag/config.py` |
| **Agent evaluation** | 24-case four-dimension suite `examples/eval_cases.json`; `evalgen.run_extended` with an `ask_fn` injection point and a deterministic stub; per-case logs; single-step three-branch routing (`retrieve` / `query` / `refuse`) | Reframe `question → expected` as "task → expected behavior", inject your own Agent callable, reuse the four dimensions and log format |
| **Bad-case attribution** | `examples/eval_run_offline.txt` / `eval_run_real.txt` record rank, retrieval score, refusal decision and evidence sentences; failing cases are kept | Four-layer triage from the log: rank / low score → retrieval, `refused` vs `should_refuse` → decision, missing evidence → trace, answer quality → generation |

> **Verifiable facts**: core uses only the Python standard library (3.8+); **118 offline tests pass**; **24-case four-dimension evaluation + 6 real-key spot checks**; latest release **v0.8.0**. The evaluation set, per-case logs and run records are all in the repository; metrics carry their sample size and scope.

**Key evidence in 30 seconds**

- **Watch**: [2-minute Agent decision walkthrough](assets/demo-walkthrough.webm) — browser recording of question in → Agent picks a branch → tool-call trace → answer with highlighted evidence; driven by offline stubs and labeled "demo data" on the page.
- **Try**: [live demo (no API key)](https://examrag-demo.app.workbuddy.host/?sharecode=YTW7YFIS3R) — ask / quiz / retrieve-only tabs with linked evidence highlighting.
- **Verify**: [24-case set](examples/eval_cases.json) + [per-case run log](examples/eval_run_real.txt) covering hit, refusal, trace and exam generation, with lexical and TF-IDF compared under the same protocol.
- **Trace**: [iteration log](examples/iteration_log.md) — every change has its commit, description and before/after metrics.
- **Review**: [portfolio entry](PORTFOLIO.md), [PRD](PRD.md), and [interactive prototype](https://examrag-prototype.app.workbuddy.host/?sharecode=RV44J2ZAG6).

> The bundled *Educational Measurement* text is for study use and contains no scanned book pages.

## The problem

Ask a model straight away and the answer reads well but has no traceable source. Read the textbook yourself and you spend the time hunting for the right paragraph.

ExamRAG keeps the "find the material" step on your machine. Retrieval is offline and visible; only the selected chunks go to the model. The prompt requires the model to use only those chunks, name the source at the end, and answer "not mentioned in the material" when the data doesn't cover the question.

## Project positioning

> **Version**: latest GitHub release is **v0.8.0** ([release notes](https://github.com/huiren789/exam-rag/releases/tag/v0.8.0)), aligned with this README and PRD: **118 tests / 24-case four-dimension evaluation / v0.8.0**.
>
> **Role fit**: the retrieval / citation / refusal backbone and evaluation method port to **knowledge-base QA / Agent evaluation / bad-case attribution**; see [MIGRATION.md](MIGRATION.md) for each recipe.

- **User and scenario**: the author is an educational-technology student; the bundled corpus came from photographing a textbook page by page. Four classmates gave real trial feedback. The longest-term user (17 days) found a conflict between this tool and a generative model on one knowledge point, traced the source back to the book, and confirmed the model was wrong — then formed a habit of spot-checking. Another user independently developed a "find question → identify topic → verify → answer" workflow and began listing all knowledge points. The positioning converged on "a tool for verifying uncertain knowledge points". Details: [`examples/user_feedback.md`](examples/user_feedback.md).
- **Product decision**: local retrieval + sentence-level evidence + explicit refusal, rather than "just wire up a model", because the user needs something checkable, not smoother wording.
- **Data habit**: reproducible evaluation sets instead of subjective tuning; data scope and model dependency are stated plainly.

## Use your own course in 30 seconds

The included material is just an example. Your notes need to be plain text with the tags the parser recognizes:

```text
【掌握·Concept name】One idea per paragraph.
【理解·Another concept】...
【了解·A third concept】...
```

The three tags — 掌握 / 理解 / 了解 (mastered / understood / familiar) — set how heavily each chunk is weighted when generating questions. Then:

```bash
python -m examrag -q "your question" --material my.txt
```

Or set `EXAMRAG_MATERIAL=my.txt` once instead of passing the flag each time. Swap the file and everything downstream keeps working: retrieval, citations, weighted question generation, the Web UI. See [Material format](#material-format) for details.

Import from PDF / Word (optional dependency):

```bash
pip install -e ".[import]"
python -m examrag --import textbook.pdf
```

Import produces a **draft only**: tagged blocks are kept as-is, untagged paragraphs are marked 【了解·待标注】. Tags drive question weighting and must be reviewed against your learning objectives before merging into `data/material.txt`. Scanned PDFs need OCR first.

## Features

- **Local lexical retrieval**: bigram counts, title boost, lower weight for table-of-contents and summary blocks. Python standard library only.
- **TF-IDF retrieval**: `--semantic`, also offline and dependency-free.
- **Vector retrieval**: `--vector`, with cached embeddings. Install `pip install -e ".[vector]"` and download a model on first use.
- **Sentence-level evidence**: results name the matched source sentences and their lexical overlap. In the Web UI, clicking a source or evidence line highlights the corresponding chunk.
- **Evaluation**: 24-case four-dimension set (hit / refusal / trace / exam generation).
- **Weighted question generation**: 掌握 chunks weighted highest, 了解 lowest.
- **Query rewriting, key-point summaries, split-concept retrieval**: all run through one `retrieve_fn` contract, so every retrieval mode gets them.
- **Offline dry-run**: `--dry-run` prints retrieval results and the assembled prompt without a network call or API key. `--vector` falls back to a deterministic stub offline.
- **Web UI and FastAPI**: three tabs (ask / quiz / retrieve-only) and six endpoints with auto-generated Swagger docs; optional token auth (Bearer / X-API-Key) and per-IP rate limiting when exposed.
- **Material import**: `--import` accepts PDF / Word / TXT and produces a draft requiring manual tag review (optional dependency).
- **118 offline tests**, CI on Python 3.8 / 3.11 / 3.13, plus ruff linting.

## Quick start

```bash
git clone https://github.com/huiren789/exam-rag.git
cd exam-rag
python -m examrag -q "What is difficulty?" --dry-run   # offline, no key
python -m examrag                                       # interactive mode
```

To call a real model, copy `.env.example` to `.env` and set `SILICONFLOW_API_KEY`. Any OpenAI-compatible endpoint works through `EXAMRAG_BASE_URL`. The [live demo](https://examrag-demo.app.workbuddy.host/?sharecode=YTW7YFIS3R) uses WorkBuddy Cloud for generation, so no key is needed there; retrieval and citation still come from the local backend.

## Web UI and HTTP API

```bash
pip install -e ".[api]"
python -m examrag.web    # http://127.0.0.1:8000
python -m examrag.api    # http://127.0.0.1:8000/docs
```

| Method | Path | Purpose |
| --- | --- | --- |
| GET | `/health` | Health check (version, chunk count, whether a key is configured) |
| POST | `/retrieve` | Local retrieval only |
| POST | `/prompt` | Assembled prompt and retrieval result, no model call |
| POST | `/agent` | Single-step decision: `retrieve` / `query` / `refuse` with a traceable trajectory |
| POST | `/ask` | Ask with retrieval, answer cites sources |
| POST | `/exam` | Generate questions weighted by mastery level |

**Before exposing the API**: auth is off by default for local development. Set `EXAMRAG_API_TOKEN` to require a Bearer / X-API-Key token on the business endpoints, and `EXAMRAG_RATE_LIMIT=N` for a per-IP per-minute limit. Keys and tokens are read only from the environment or `.env`, never from HTTP requests or responses. Full request/response examples: `examples/api_examples.txt`.

## Evaluation

**Four-dimension evaluation** (current protocol): `examples/eval_cases.json` holds 24 cases — 10 hit, 6 refusal, 4 trace, 4 exam generation, labeled against the textbook only.

```bash
python -m examrag.evaluate --mode lexical --extended --ask offline --log examples/eval_run_offline.txt
python -m examrag.evaluate --cases examples/eval_cases_real6.json --mode lexical --extended \
  --ask real --max-tokens 128 --log examples/eval_run_real.txt
```

`--ask offline` uses a deterministic stub to evaluate the retrieve → refusal decision → evidence contract without calling a model; `--ask real` calls the model per case. Generation-layer evidence comes from a 6-case real-key spot check covering all four dimensions. Metrics, sample sizes, protocol and raw per-case output: [evaluation report](examples/eval_report.md), [offline log](examples/eval_run_offline.txt), [real-key log](examples/eval_run_real.txt).

## Material format

Write one concept per paragraph and mark each block with 掌握 / 理解 / 了解. The bundled material has **117 blocks: 111 tagged plus 6 heading lines**, covering chapters 1, 2, 4, 5, 6 and 7 plus end-of-chapter summaries and exercises. Chapter 3 has no body blocks in the source material.

## Known limitations

- Default retrieval matches words. TF-IDF helps with different phrasing; embeddings are needed for synonym-level recall.
- Evidence sentences are split on Chinese punctuation. Very long or cross-sentence claims may be located imprecisely.
- No conversation history; each question is retrieved independently. No permission / tenant isolation and no incremental indexing.
- PDF / Word / TXT import generates a draft only — tags must be reviewed by hand before merging.
- The HTTP API binds to 127.0.0.1 by default; token auth and per-IP rate limiting are available before exposing it.
- The evaluation is retrieval-layer, on small self-built samples; metrics are for same-protocol regression comparison, not success-rate estimates.
- Answer quality depends on the configured model. Real-key calls for ask / exam / topic are recorded in `examples/real_run.txt`. Default timeout is 90 seconds; `EXAMRAG_TIMEOUT=180` with `EXAMRAG_MAX_TOKENS=256` helps if the model is slow.
- Don't put API keys in material files. Untrusted material can carry prompt injection.

## Roadmap

- [x] Lexical retrieval, weighted question generation, query rewriting, offline dry-run
- [x] Unit tests, CI, four-dimension evaluation, per-case logs
- [x] Web UI, optional TF-IDF and embedding retrieval, FastAPI with six endpoints
- [x] Single-step three-branch Agent routing with a traceable trajectory
- [x] PDF / Word import producing a draft for manual review
- [ ] Multi-step Agent trajectory / tool-call evaluation
- [ ] Automated bad-case attribution and dashboard
- [ ] Multi-turn context, permission / tenant isolation, incremental indexing

## Docs

[Migration guide](MIGRATION.md) · [中文完整文档](README.md) · [Architecture decisions](docs/adr) · [Contributing](CONTRIBUTING.md) · [Changelog](CHANGELOG.md)

## License

[MIT](LICENSE) © 2026 huiren789
