# ExamRAG — RAG ＋ 평가 체계의 AI 애플리케이션, 강의 복습에서 시작

[![tests](https://github.com/huiren789/exam-rag/actions/workflows/tests.yml/badge.svg)](https://github.com/huiren789/exam-rag/actions/workflows/tests.yml)
![Python 3.8+](https://img.shields.io/badge/Python-3.8%2B-blue)
![MIT](https://img.shields.io/badge/license-MIT-green)
[![Live demo](https://img.shields.io/badge/demo-live-green)](https://examrag-demo.app.workbuddy.host/?sharecode=YTW7YFIS3R)

<div align="center">

<img src="assets/demo.png" alt="ExamRAG 데모: 질문, 검색, 출처" width="880">

**RAG ＋ 평가 체계의 AI 애플리케이션 —— 이식 가능한 검색 증강 골격**

출발점은 「강의 복습 도우미」였습니다. 로컬 검색, 문장 단위 근거, 자료에 없으면 명확히 거부합니다. 그리고 **24개 문항·4개 차원 평가**(적중 / 거부 / 출처 추적 / 출제)로 동작을 재현 가능한 데이터에 고정했습니다.
같은 골격을 **지식베이스 QA / Agent 평가 / 배드케이스 분석** 세 가지 장면으로 이식할 수 있습니다. 항목마다 「현재 기능 / 이식 방법 / 향후 계획」을 구분해 적었으며, 과장하지 않았습니다.

[Studio 인터랙티브 데모(정적)](https://huiren789.github.io/exam-rag/studio/) · [온라인 데모(API 키 불필요)](https://examrag-demo.app.workbuddy.host/?sharecode=YTW7YFIS3R) ·
[**이식 가이드(세 가지 직무 장면)**](MIGRATION.md) ·
[해결하는 문제](#해결하는-문제) ·
[이식성](#이식성하나의-골격과-세-가지-장면) ·
[30초 만에 내 과목으로 바꾸기](#30초-만에-내-과목으로-바꾸기)

</div>

**언어**：[中文](README.md) · [English](README_en.md) · [日本語](README_ja.md) · **한국어** · [Español](README_es.md)

> 포함된 「교육 측정」 자료는 예시입니다. `data/material.txt`를 바꾸면 같은 절차로 모든 과목에 쓸 수 있습니다. 검색 핵심은 Python 표준 라이브러리뿐입니다. **정직한 수치**: **107개 오프라인 테스트**, **24개 문항·4차원 평가 + 6개 실제 키 점검**, 최신 release는 **v0.8.0**. 평가는 **검색 계층의 소표본**이며 Agent 평가 플랫폼도 성공률 추정도 아닙니다.

## 해결하는 문제

LLM에 바로 물어보면 문장은 자연스럽지만 출처를 찾을 수 없습니다. 교재를 직접 읽으면 필요한 부분을 찾는 데 시간이 걸립니다.

ExamRAG는 「자료 찾기」를 내 컴퓨터에서 합니다. 검색은 오프라인으로 돌고 결과가 화면에 보입니다. 선택한 블록만 모델에 보내며, 그 자료만 쓸 것·끝에 출처를 적을 것·자료에 없으면 「자료에 없음」이라고 답할 것을 프롬프트로 요구합니다.

## 이식성: 하나의 골격과 세 가지 장면

| 장면 | 현재 기능(이 저장소에서 확인 가능) | 이식 방법([이식 가이드](MIGRATION.md)을 따름. 완성품이 아님) | 향후 계획(미구현. 구현했다고 말하지 말 것) |
| --- | --- | --- | --- |
| **지식베이스 QA** | 세 검색기가 하나의 `retrieve_fn` 계약 사용; 문장 단위 근거; 명확한 거부; `data/material.txt` 전체 교체 가능 | 자료와 태그 체계를 바꾸고 `service.prepare_question`과 근거 체인을 재사용. 임계값은 `examrag/config.py` | 멀티턴 문맥, 권한 / 테넌트 격리, 증분 인덱싱 |
| **Agent 평가** | 24개 문항·4차원 평가집 `examples/eval_cases.json`; `evalgen.run_extended`의 `ask_fn` 주입 지점과 결정론적 스텁; 항목별 로그 | `question → expected`를 「작업 → 기대 동작」으로 바꾸고 자기 Agent callable을 주입해 4차원과 로그 형식 재사용 | 다단계 Agent 궤적 / 도구 호출 평가는 **미구현**. 이 프로젝트는 「검색 → 거부 → 출처 표기」 경로를 평가함 |
| **배드케이스 분석** | `examples/eval_run_offline.txt` / `eval_run_real.txt`에 순위·검색 점수·거부 판정·근거 문장 기록. 실패 사례는 삭제하지 않음 | 로그에서 수동 4단계 분류: 순위 / 낮은 점수→검색 계층, `refused`와 `should_refuse` 불일치→판정 계층, 근거 누락→출처 계층, 답변만 불량→생성 계층 | 자동 분석기 / 대시보드는 **없음**. 수동 로그 확인만 가능 |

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

또는 `EXAMRAG_MATERIAL=my.txt`를 한 번 설정하면 매번 인자를 넣지 않아도 됩니다. 파일을 바꿔도 검색·출처·가중 출제·웹 UI가 그대로 동작합니다. 특정 과목에 묶인 도구가 아니라는 뜻입니다. 형식의 자세한 내용은 [자료 형식](#자료-형식)을 보세요.

## 주요 기능

- **로컬 어휘 검색**: bigram 빈도, 제목 가중, 목차·요약 블록 감점. 표준 라이브러리만 사용.
- **TF-IDF 검색**: `--semantic`. 마찬가지로 오프라인이며 의존성이 없습니다.
- **벡터 검색**: `--vector`. embedding을 캐시합니다. 첫 실행 시 `pip install -e ".[vector]"`와 모델 다운로드가 필요합니다.
- **문장 단위 근거**: 검색 결과에 맞은 원문 문장과 어휘 겹침이 표시됩니다. 웹 UI에서 출처나 근거 줄을 클릭하면 해당 자료 블록이 하이라이트됩니다.
- **가중 출제**: 掌握 ×3 / 理解 ×2 / 了解 ×1.
- **질문 재작성·핵심 요약·병렬 개념 분리 검색**: 모두 하나의 `retrieve_fn` 계약을 거치므로 모든 검색 모드에 적용됩니다.
- **오프라인 dry-run**: `--dry-run`으로 검색 결과와 조립된 프롬프트를 보여줍니다. 통신이나 키가 필요 없습니다. `--vector`를 함께 써도 결정론적 스텁을 쓰므로 모델을 읽지 않습니다.
- **웹 UI와 FastAPI**: 세 탭(질문 / 출제 / 검색만)과 다섯 엔드포인트, Swagger 자동 생성. 공개 시 토큰 인증(Bearer / X-API-Key)과 IP별 요청 제한을 켤 수 있습니다.
- **자료 가져오기**: `--import`가 PDF / Word / TXT를 지원하며, 생성된 초안의 태그는 사람이 확인해야 합니다(선택 의존성).
- **107개 오프라인 테스트**, CI는 Python 3.8 / 3.11 / 3.13 및 ruff 정적 검사.

## 빠른 시작

```bash
git clone https://github.com/huiren789/exam-rag.git
cd exam-rag
python -m examrag -q "난이도란" --dry-run   # 오프라인, 키 불필요
python -m examrag                             # 대화형 모드
```

실제 모델을 호출하려면 `.env.example`을 `.env`로 복사하고 `SILICONFLOW_API_KEY`를 설정하세요. OpenAI 호환 엔드포인트는 `EXAMRAG_BASE_URL`로 바꿀 수 있습니다. 위의 [데모](https://examrag-demo.app.workbuddy.host/?sharecode=YTW7YFIS3R)는 생성에 WorkBuddy Cloud를 쓰므로 키가 필요 없고, 검색과 출처는 로컬 백엔드가 맡습니다.

## 검색 평가

`examples/eval_cases.json`에 **24개 문항·4차원 평가집**이 있습니다. 적중 10 / 거부 6 / 출처 추적 4 / 출제 4이며, 기대 블록·거부 플래그·근거 키워드를 담고 있습니다.

```bash
python -m examrag.evaluate --mode lexical --extended --ask offline --json
```

4차원은 다음과 같습니다: **적중**(기대 블록이 검색되었는지), **거부**(범위 밖 질문을 올바르게 거부했는지), **출처 추적**(근거 문장이 원문을 가리키는지), **출제**(掌握 수준 블록에서 출제되었는지). 별도 6개 실제 키 점검은 `examples/eval_cases_real6.json`, 항목별 기록은 `examples/eval_run_offline.txt`와 `examples/eval_run_real.txt`에 있습니다.

예전 9문항 세트는 **과거 기준선일 뿐**입니다(현재 지표가 아님).

| 모드 | hit@1 | hit@3 | MRR |
| --- | --- | --- | --- |
| 어휘(기본) | 0.778 | 0.889 | 0.815 |
| TF-IDF | 0.556 | 1.000 | 0.741 |

이 수치는 직접 만든 소표본에 대한 회귀 지표이며, 실제 학습에서 맞는 비율이나 성공률을 뜻하지 않습니다. **검색 계층 평가이며 Agent 평가가 아닙니다.** 각 장면의 정직한 경계는 [이식 가이드](MIGRATION.md)를 보세요.

## 자료 형식

한 문단에 개념 하나를 쓰고 각 블록에 掌握 / 理解 / 了解 태그를 붙입니다. 포함된 「교육 측정」 자료는 **112개 태그 블록과 6줄의 제목**으로 제1·2·4·5·6·7장 본문과 단원 말 요약·연습을 담고 있습니다. 원본 자료에 3장 본문 블록이 없어 그 공백은 있는 그대로 적었으며 임의로 채우지 않았습니다.

## 제한 사항

- 기본 검색은 어휘 매칭입니다. 표현 차이는 TF-IDF로 어느 정도 줄지만, 동의어 수준의 검색에는 embedding이 필요합니다.
- 근거 문장은 중국어 문장부호를 기준으로 자릅니다. 매우 긴 문장이나 여러 문장에 걸친 서술은 위치가 어긋날 수 있습니다.
- 대화 문맥은 유지하지 않습니다. 각 질문이 독립적으로 검색하며, 권한 / 테넌트 격리와 증분 인덱싱도 없습니다.
- PDF / Word / TXT 가져오기는 초안만 생성합니다. 태그는 사람이 직접 확인해야 합니다.
- HTTP API는 기본적으로 127.0.0.1에서 듣습니다. 공개 시 토큰 인증과 IP별 요청 제한을 사용할 수 있습니다.
- 실제 키 호출은 2026-11-29에 확인했습니다(`examples/real_run.txt`).
- **평가는 검색 계층입니다.** 다단계 Agent 궤적 / 도구 호출 평가와 배드케이스 자동 분석 도구는 아직 없습니다.
- 키를 자료 파일에 넣지 마세요. 신뢰할 수 없는 자료는 프롬프트 인젝션이 될 수 있습니다.

## 문서

[이식 가이드](MIGRATION.md) · [中文 전체 문서](README.md) · [English](README_en.md) · [日本語](README_ja.md) · [설계 판단](docs/adr) · [기여 방법](CONTRIBUTING.md) · [변경 이력](CHANGELOG.md)

## 라이선스

[MIT](LICENSE) © 2026 huiren789
