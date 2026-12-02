# ExamRAG — RAG ＋ 평가 체계의 AI 애플리케이션

[![tests](https://github.com/huiren789/exam-rag/actions/workflows/tests.yml/badge.svg)](https://github.com/huiren789/exam-rag/actions/workflows/tests.yml)
![Python 3.8+](https://img.shields.io/badge/Python-3.8%2B-blue)
![MIT](https://img.shields.io/badge/license-MIT-green)
[![Live demo](https://img.shields.io/badge/demo-live-green)](https://examrag-demo.app.workbuddy.host/?sharecode=YTW7YFIS3R)

<div align="center">

<img src="assets/demo.png" alt="ExamRAG 데모: 질문, 검색, 출처" width="880">

**재현 가능한 평가를 갖춘 이식 가능한 RAG 골격**

로컬 검색, 문장 단위 근거, 자료에 없으면 명확히 거부합니다. **24개 문항·4개 차원 평가**(적중 / 거부 / 출처 추적 / 출제)로 동작을 재현 가능한 데이터에 고정했습니다. 같은 골격을 **지식베이스 QA / Agent 평가 / 배드케이스 분석** 세 가지 장면으로 이식할 수 있습니다.

[▶ 2분간의 Agent 판단 데모](assets/demo-walkthrough.webm) — 질문 → Agent 판단 → 도구 호출 → 출처가 붙은 답변.

[Studio 인터랙티브 데모(정적)](https://huiren789.github.io/exam-rag/studio/) · [온라인 데모(API 키 불필요)](https://examrag-demo.app.workbuddy.host/?sharecode=YTW7YFIS3R) ·
[**이식 가이드(세 가지 직무 장면)**](MIGRATION.md) ·
[해결하는 문제](#해결하는-문제) ·
[30초 만에 내 과목으로 바꾸기](#30초-만에-내-과목으로-바꾸기)

</div>

**언어**：[中文](README.md) · [English](README_en.md) · [日本語](README_ja.md) · **한국어** · [Español](README_es.md)

> **이식성 요약**：왼쪽 열은 이 저장소에서 확인 가능한 구현 기능, 오른쪽 열은 [이식 가이드](MIGRATION.md)의 절차입니다. 평가는 「검색 → 거부 → 출처 표기」 경로를 대상으로 합니다. 다단계 Agent 궤적 평가와 배드케이스 자동 분석은 [Roadmap](#roadmap)에 있습니다.

| 장면 | 구현 기능(확인 가능) | 이식 절차([이식 가이드](MIGRATION.md) 참조) |
| --- | --- | --- |
| **지식베이스 QA** | 세 검색기가 하나의 `retrieve_fn` 계약 사용; 문장 단위 근거; 명확한 거부; `data/material.txt` 전체 교체 가능 | 자료와 태그 체계를 바꾸고 `service.prepare_question`과 근거 체인을 재사용. 임계값은 `examrag/config.py` |
| **Agent 평가** | 24개 문항·4차원 평가집 `examples/eval_cases.json`; `evalgen.run_extended`의 `ask_fn` 주입 지점과 결정론적 스텁; 항목별 로그; 단일 단계三分分支 라우팅(`retrieve` / `query` / `refuse`) | `question → expected`를 「작업 → 기대 동작」으로 바꾸고 자기 Agent callable을 주입해 4차원과 로그 형식 재사용 |
| **배드케이스 분석** | `examples/eval_run_offline.txt` / `eval_run_real.txt`에 순위·검색 점수·거부 판정·근거 문장 기록. 실패 사례는 삭제하지 않음 | 로그에서 4단계 분류: 순위 / 낮은 점수→검색 계층, `refused`와 `should_refuse` 불일치→판정 계층, 근거 누락→출처 계층, 답변 품질→생성 계층 |

> **확인 가능한 사실**：검색 핵심은 Python 표준 라이브러리뿐(3.8+); **118개 오프라인 테스트 전부 통과**; **24개 문항·4차원 평가 + 6개 실제 키 점검**; 최신 release는 **v0.8.0**. 평가집·항목별 로그·실행 기록은 모두 저장소 안에 있으며, 지표에는 표본 수와 산출 기준을 함께 적었습니다.

**30초에 보는 핵심 증거**

- **보다**: [2분간의 Agent 판단 데모](assets/demo-walkthrough.webm) — 실제 브라우저 조회 기록. 질문 → Agent 분기 선택 → 도구 호출 → 출처가 강조된 답변. 오프라인 스텁으로 구동하며 화면에 「데모 데이터」로 표시.
- **써보다**: [온라인 데모(키 불필요)](https://examrag-demo.app.workbuddy.host/?sharecode=YTW7YFIS3R) — 질문 / 출제 / 검색만 세 탭, 출처 연동 하이라이트.
- **검증하다**: [24문항 평가집](examples/eval_cases.json)과 [항목별 실행 기록](examples/eval_run_real.txt) — 적중·거부·출처 추적·출제를 담고 어휘와 TF-IDF를 같은 조건에서 비교.
- **추적하다**: [반복 기록](examples/iteration_log.md) — 각 변경에 commit, 설명, 전후 지표를 기록.
- **검토하다**: [포트폴리오入口](PORTFOLIO.md), [PRD](PRD.md), [인터랙티브 프로토타입](https://examrag-prototype.app.workbuddy.host/?sharecode=RV44J2ZAG6).

> 포함된 「교육 측정」 자료는 학습용 텍스트이며 원서 스캔 이미지는 포함하지 않습니다.

## 해결하는 문제

LLM에 바로 물어보면 문장은 자연스럽지만 출처를 찾을 수 없습니다. 교재를 직접 읽으면 필요한 부분을 찾는 데 시간이 걸립니다.

ExamRAG는 「자료 찾기」를 내 컴퓨터에서 합니다. 검색은 오프라인으로 돌고 결과가 화면에 보입니다. 선택한 블록만 모델에 보내며, 그 자료만 쓸 것·끝에 출처를 적을 것·자료에 없으면 「자료에 없음」이라고 답할 것을 프롬프트로 요구합니다.

## 프로젝트 위치

> **버전**：최신 GitHub release는 **v0.8.0**（[릴리스 노트](https://github.com/huiren789/exam-rag/releases/tag/v0.8.0)）。README와 PRD도 같은 기준입니다：**118 테스트 / 24문항·4차원 평가 / v0.8.0**.
>
> **직무 적합성**：검색 / 출처 / 거부 골격과 평가 방법을 **지식베이스 QA / Agent 평가 / 배드케이스 분석**에 이식할 수 있습니다. 각 절차는 [MIGRATION.md](MIGRATION.md) 참조.

- **사용자와 장면**：작성자는 교육기술학 전공 학생이며, 포함된 자료는 교재를 한 페이지씩 촬영해 만들었습니다. 네 명에게서 실제 사용 피드백을 받았습니다. 가장 오래 사용한 사용자(17일)는 본 도구와 생성형 AI의 답이 같은 지식점에서 달라지자 출처를 따라 교재를 확인해 AI 쪽 오류를 확인했고, 이후 발췌 검증 습관을 만들었습니다. 다른 사용자는 안내 없이 「문제 찾기 → 출제 포인트 생각하기 → 확인 → 문제에 맞춰 답하기」 흐름을 만들고 지식점 목록도 작성했습니다. 위치는 「불확실한 지식점을 확인하는 도구」로 수렴했습니다. 자세한 내용은 [`examples/user_feedback.md`](examples/user_feedback.md)。
- **제품 판단**：「모델만 연결하면 끝」이 아니라 「로컬 검색 + 문장 단위 근거 + 명확한 거부」를 택했습니다. 사용자가 필요한 것은 매끄러운 문장이 아니라 확인 가능한 근거이기 때문입니다.
- **데이터 습관**：주관적 조정 대신 재현 가능한 평가 세트를 씁니다. 데이터 범위와 모델 의존성은 명시합니다.

## 30초 만에 내 과목으로 바꾸기

포함된 자료는 예시일 뿐입니다. 노트를 다음 형식의 일반 텍스트로 정리하세요. 태그 이름은 중국어 그대로 두어야 합니다. 파서가 이 문자열만 인식합니다.

```text
【掌握·개념 이름】한 문단으로 개념을 설명하는 본문.
【理解·다른 개념】……
【了解·세 번째 개념】……
```

세 태그(掌握 / 理解 / 了解 = 숙달 / 이해 / 파악)가 출제 가중치를 정합니다. 그다음:

```bash
python -m examrag -q "내 질문" --material my.txt
```

또는 `EXAMRAG_MATERIAL=my.txt`를 한 번 설정하면 매번 인자를 넣지 않아도 됩니다. 파일을 바꿔도 검색·출처·가중 출제·웹 UI가 그대로 동작합니다. 형식의 자세한 내용은 [자료 형식](#자료-형식)을 보세요.

PDF / Word 가져오기(선택 의존성):

```bash
pip install -e ".[import]"
python -m examrag --import textbook.pdf
```

가져오기는 **초안만** 생성합니다. 태그가 붙은 블록은 그대로 두고, 태그 없는 문단에는 【了解·待标注】를 붙입니다. 태그는 출제 가중치를 정하므로 `data/material.txt`에 합치기 전에 학습 목표에 맞춰 사람이 확인해야 합니다. 스캔본 PDF는 먼저 OCR이 필요합니다.

## 주요 기능

- **로컬 어휘 검색**: bigram 빈도, 제목 가중, 목차·요약 블록 감점. 표준 라이브러리만 사용.
- **TF-IDF 검색**: `--semantic`. 마찬가지로 오프라인이며 의존성이 없습니다.
- **벡터 검색**: `--vector`. embedding을 캐시합니다. 첫 실행 시 `pip install -e ".[vector]"`와 모델 다운로드가 필요합니다.
- **문장 단위 근거**: 검색 결과에 맞은 원문 문장과 어휘 겹침이 표시됩니다. 웹 UI에서 출처나 근거 줄을 클릭하면 해당 블록이 하이라이트됩니다.
- **평가**: 24개 문항·4차원 평가집(적중 / 거부 / 출처 추적 / 출제).
- **가중 출제**: 掌握 가중치가 가장 높고 了解가 가장 낮습니다.
- **질문 재작성·핵심 요약·병렬 개념 분리 검색**: 모두 하나의 `retrieve_fn` 계약을 거치므로 모든 검색 모드에 적용됩니다.
- **오프라인 dry-run**: `--dry-run`으로 검색 결과와 조립된 프롬프트를 보여줍니다. 통신이나 키가 필요 없습니다. `--vector`를 함께 써도 결정론적 스텁을 씁니다.
- **웹 UI와 FastAPI**: 세 탭과 6개 엔드포인트, Swagger 자동 생성. 공개 시 토큰 인증과 IP별 요청 제한을 켤 수 있습니다.
- **자료 가져오기**: `--import`가 PDF / Word / TXT를 지원하며, 생성된 초안의 태그는 사람이 확인해야 합니다.
- **118개 오프라인 테스트**, CI는 Python 3.8 / 3.11 / 3.13 및 ruff 정적 검사.

## 빠른 시작

```bash
git clone https://github.com/huiren789/exam-rag.git
cd exam-rag
python -m examrag -q "난이도란" --dry-run   # 오프라인, 키 불필요
python -m examrag                             # 대화형 모드
```

실제 모델을 호출하려면 `.env.example`을 `.env`로 복사하고 `SILICONFLOW_API_KEY`를 설정하세요. OpenAI 호환 엔드포인트는 `EXAMRAG_BASE_URL`로 바꿀 수 있습니다. [데모](https://examrag-demo.app.workbuddy.host/?sharecode=YTW7YFIS3R)는 생성에 WorkBuddy Cloud를 쓰므로 키가 필요 없고, 검색과 출처는 로컬 백엔드가 맡습니다.

## 웹 UI와 HTTP API

```bash
pip install -e ".[api]"
python -m examrag.web    # http://127.0.0.1:8000
python -m examrag.api    # http://127.0.0.1:8000/docs
```

| 메서드 | 경로 | 용도 |
| --- | --- | --- |
| GET | `/health` | 헬스 체크(버전, 블록 수, 키 설정 여부) |
| POST | `/retrieve` | 로컬 검색만 |
| POST | `/prompt` | 조립된 프롬프트와 검색 결과(모델 호출 없음) |
| POST | `/agent` | 단일 단계 판단: `retrieve` / `query` / `refuse` 와 궤적 |
| POST | `/ask` | 질문. 검색 후 모델 호출, 출처 표기 |
| POST | `/exam` | 숙달 수준으로 가중 출제 |

**공개 전**: 인증은 기본적으로 꺼져 있습니다. `EXAMRAG_API_TOKEN`을 설정하면 업무 엔드포인트에 토큰(Bearer / X-API-Key)이 필요하고, `EXAMRAG_RATE_LIMIT=N`으로 IP별 제한을 걸 수 있습니다. 키와 토큰은 환경 변수 또는 `.env`에서만 읽으며 HTTP 요청·응답에 포함하지 않습니다. 전체 예시는 `examples/api_examples.txt`。

## 검색 평가

**4차원 평가**(현재 기준): `examples/eval_cases.json`은 24개 문항(적중 10 / 거부 6 / 출처 추적 4 / 출제 4)이며 교재만을 근거로 주석을 달았습니다.

```bash
python -m examrag.evaluate --mode lexical --extended --ask offline --log examples/eval_run_offline.txt
python -m examrag.evaluate --cases examples/eval_cases_real6.json --mode lexical --extended \
  --ask real --max-tokens 128 --log examples/eval_run_real.txt
```

`--ask offline`은 결정론적 스텁으로 「검색 → 거부 판정 → 근거 부여」 계약을 모델 없이 평가합니다. `--ask real`은 문항마다 모델을 호출합니다. 생성층 증거는 4차원을 모두 다루는 6개 실제 키 점검입니다. 지표·표본 수·산출 기준·항목별 출력은 [평가 보고서](examples/eval_report.md)、[오프라인 기록](examples/eval_run_offline.txt)、[실제 키 기록](examples/eval_run_real.txt) 참조.

## 자료 형식

한 문단에 개념 하나를 쓰고 각 블록에 掌握 / 理解 / 了解 태그를 붙입니다. 포함된 자료는 **117개 블록(111개 태그 블록과 6줄의 제목)**으로 제1·2·4·5·6·7장과 단원 말 요약·연습을 담고 있습니다. 원본 자료에 3장 본문 블록은 없습니다.

## 제한 사항

- 기본 검색은 어휘 매칭입니다. 표현 차이는 TF-IDF로 어느 정도 줄지만, 동의어 수준의 검색에는 embedding이 필요합니다.
- 근거 문장은 중국어 문장부호를 기준으로 자릅니다. 매우 긴 문장이나 여러 문장에 걸친 서술은 위치가 어긋날 수 있습니다.
- 대화 문맥은 유지하지 않습니다. 각 질문이 독립적으로 검색하며, 권한 / 테넌트 격리와 증분 인덱싱도 없습니다.
- PDF / Word / TXT 가져오기는 초안만 생성합니다. 태그는 사람이 직접 확인해야 합니다.
- HTTP API는 기본적으로 127.0.0.1에서 듣습니다. 공개 시 토큰 인증과 IP별 요청 제한을 사용할 수 있습니다.
- 평가는 검색 계층의 소표본이며, 지표는 같은 조건에서의 회귀 비교용이지 성공률 추정이 아닙니다.
- 답변 품질은 설정한 모델에 달려 있습니다. 실제 키 호출 기록은 `examples/real_run.txt`。기본 타임아웃은 90초이며, 느릴 경우 `EXAMRAG_TIMEOUT=180`와 `EXAMRAG_MAX_TOKENS=256`을 설정할 수 있습니다.
- 키를 자료 파일에 넣지 마세요. 신뢰할 수 없는 자료는 프롬프트 인젝션이 될 수 있습니다.

## Roadmap

- [x] 어휘 검색, 가중 출제, 질문 재작성, 오프라인 dry-run
- [x] 단위 테스트, CI, 4차원 평가, 항목별 로그
- [x] 웹 UI, TF-IDF / embedding 검색, 6개 엔드포인트 FastAPI
- [x] 단일 단계三分分支 Agent 라우팅과 궤적
- [x] PDF / Word 가져오기(초안 생성과 수동 확인)
- [ ] 다단계 Agent 궤적 / 도구 호출 평가
- [ ] 배드케이스 자동 분석과 대시보드
- [ ] 멀티턴 문맥, 권한 / 테넌트 격리, 증분 인덱싱

## 문서

[이식 가이드](MIGRATION.md) · [中文 전체 문서](README.md) · [English](README_en.md) · [日本語](README_ja.md) · [설계 판단](docs/adr) · [기여 방법](CONTRIBUTING.md) · [변경 이력](CHANGELOG.md)

## 라이선스

[MIT](LICENSE) © 2026 huiren789
