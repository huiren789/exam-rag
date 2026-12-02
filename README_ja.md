# ExamRAG — RAG ＋ 評価体系の AI アプリケーション

[![tests](https://github.com/huiren789/exam-rag/actions/workflows/tests.yml/badge.svg)](https://github.com/huiren789/exam-rag/actions/workflows/tests.yml)
![Python 3.8+](https://img.shields.io/badge/Python-3.8%2B-blue)
![MIT](https://img.shields.io/badge/license-MIT-green)
[![Live demo](https://img.shields.io/badge/demo-live-green)](https://examrag-demo.app.workbuddy.host/?sharecode=YTW7YFIS3R)

<div align="center">

<img src="assets/demo.png" alt="ExamRAG デモ：質問・検索・出典" width="880">

**再現可能な評価を備えた、移植可能な RAG の骨格**

ローカル検索、文単位の出典、資料になければ明確に拒答します。**24 問・4 分類の評価**（命中 / 拒答 / 溯源 / 出題）で挙動を再現可能なデータに固定しました。同じ骨格を **知識ベース QA / Agent 評価 / バッドケース分析** の三つの場面へ移植できます。

[▶ 2 分間の Agent 判断デモ](assets/demo-walkthrough.webm) — 質問 → Agent が判断 → ツール呼び出し → 出典付き回答。

[Studio インタラクティブデモ（静的）](https://huiren789.github.io/exam-rag/studio/) · [オンラインデモ（API キー不要）](https://examrag-demo.app.workbuddy.host/?sharecode=YTW7YFIS3R) ·
[**移行ガイド（三つの職種場面）**](MIGRATION.md) ·
[解決する問題](#解決する問題) ·
[30 秒で自分の科目に切り替える](#30-秒で自分の科目に切り替える)

</div>

**言語**：[中文](README.md) · [English](README_en.md) · **日本語** · [한국어](README_ko.md) · [Español](README_es.md)

> **移植性の概要**：左列は本リポジトリで確認できる実装済み機能、右列は[移行ガイド](MIGRATION.md)の手順です。評価は「検索 → 拒答 → 出典」の経路を対象とします。多段 Agent の軌跡評価とバッドケースの自動分析は [Roadmap](#roadmap) にあります。

| 場面 | 実装済み機能（確認可能） | 移行手順（[移行ガイド](MIGRATION.md)参照） |
| --- | --- | --- |
| **知識ベース QA** | 三つの検索器が同一の `retrieve_fn` 契約；文単位の根拠；明確な拒答；`data/material.txt` を丸ごと差し替え可能 | 資料とタグ体系を替え、`service.prepare_question` と証拠チェーンを流用。しきい値は `examrag/config.py` |
| **Agent 評価** | 24 問・4 分類の評価集 `examples/eval_cases.json`；`evalgen.run_extended` の `ask_fn` 注入点と決定的スタブ；逐次ログ；単ステップ三分岐ルーティング（`retrieve` / `query` / `refuse`） | `question → expected` を「タスク → 期待挙動」に書き換え、独自の Agent callable を注入して 4 分類とログ形式を再利用 |
| **バッドケース分析** | `examples/eval_run_offline.txt` / `eval_run_real.txt` に順位・検索スコア・拒答判定・根拠文を記録。失敗例は削除しない | ログから四層に分類：順位 / 低スコア→検索層、`refused` と `should_refuse` の不一致→判定層、根拠欠落→溯源層、回答の質→生成層 |

> **確認できる事実**：検索コアは Python 標準ライブラリのみ（3.8+）；**118 件のオフラインテストが全て通過**；**24 問・4 分類の評価 ＋ 6 問の実キー抽检**；最新 release は **v0.8.0**。評価集・逐次ログ・実行記録はすべてリポジトリ内にあり、指標には標本数と算出条件を添えています。

**30 秒で見る主要な証拠**

- **見る**：[2 分間の Agent 判断デモ](assets/demo-walkthrough.webm) — 実ブラウザの操作記録。質問 → Agent の分岐選択 → ツール呼び出し → 出典がハイライトされた回答。オフライン桩で駆動し、ページ上は「デモデータ」と明記。
- **試す**：[オンラインデモ（キー不要）](https://examrag-demo.app.workbuddy.host/?sharecode=YTW7YFIS3R) — 質問 / 出題 / 検索のみの三タブ、出典との連動ハイライト。
- **検証する**：[24 問の評価集](examples/eval_cases.json) と [逐次実行記録](examples/eval_run_real.txt) — 命中・拒答・溯源・出題を収録し、語彙と TF-IDF を同一条件で比較。
- **追跡する**：[イテレーションログ](examples/iteration_log.md) — 各変更に commit、説明、前後の指標を記録。
- **審査する**：[作品集入口](PORTFOLIO.md)、[PRD](PRD.md)、[インタラクティブ原型](https://examrag-prototype.app.workbuddy.host/?sharecode=RV44J2ZAG6)。

> 同梱の「教育測定」教材は学習用途のテキストで、原書のスキャン画像は含みません。

## 解決する問題

いきなり LLM に聞くと、文章は整っていても出典が分かりません。教科書を自分で読むと、今必要な一節を探す方に時間がかかります。

ExamRAG は「資料を探す」部分を自分の機械で行います。検索はオフラインで、結果も画面に出ます。選んだブロックだけをモデルに渡し、その資料だけを使うこと・最後に出典を書くこと・資料になければ「資料に記載なし」と答えることをプロンプトで要求します。

## プロジェクトの位置づけ

> **バージョン**：最新 release は **v0.8.0**（[リリースノート](https://github.com/huiren789/exam-rag/releases/tag/v0.8.0)）。README と PRD も同じ基準です：**118 テスト / 24 問・4 分類評価 / v0.8.0**。
>
> **職種への適合**：検索 / 出典 / 拒答の骨格と評価手法を **知識ベース QA / Agent 評価 / バッドケース分析** に移植できます。各手順は [MIGRATION.md](MIGRATION.md) を参照してください。

- **ユーザーと場面**：作者は教育技術学の学生で、同梱コーパスは教科書を一頁ずつ撮影して作成しました。四人から実際の利用フィードバックを得ています。最も長く使った利用者（17 日）は、本ツールと生成 AI の答えが同じ知識点で矛盾した際、出典を辿って教科書を確認し AI 側の誤りを確かめたうえで、抽出チェックの習慣を身につけました。別の利用者は案内なしで「問題を探す → 出題ポイントを考える → 確認する → 問題に合わせて答える」という流れを作り、知識点のリストも作成しました。位置づけは「不確かな知識点を確認する道具」に収束しています。詳細は [`examples/user_feedback.md`](examples/user_feedback.md)。
- **製品判断**：「モデルを繋ぐだけ」ではなく「ローカル検索 ＋ 文単位の根拠 ＋ 明確な拒答」を選びました。利用者が必要としているのは整った言葉ではなく、確認できる根拠だからです。
- **データ習慣**：主観的な調整ではなく、再現可能な評価セットを使います。データ範囲とモデル依存は明記しています。

## 30 秒で自分の科目に切り替える

同梱教材は例にすぎません。ノートを次の形式のプレーンテキストに整えます。タグ名は中国語のままにしてください（解析器がこの文字列だけを認識します）。

```text
【掌握·概念名】概念を一段で説明する本文。
【理解·別の概念】……
【了解·三つ目の概念】……
```

3 つのタグ（掌握 / 理解 / 了解＝習得・理解・把握）が出題時の重み付けを決めます。あとは：

```bash
python -m examrag -q "あなたの質問" --material my.txt
```

または `EXAMRAG_MATERIAL=my.txt` を一度設定すれば、毎回引数を書かなくて済みます。ファイルを替えても検索・出典・重み付き出題・Web UI はそのまま動きます。形式の詳細は[資料形式](#資料形式)を参照してください。

PDF / Word からの取り込み（任意依存）：

```bash
pip install -e ".[import]"
python -m examrag --import textbook.pdf
```

取り込みは**下書きのみ**を生成します。タグ付きブロックはそのまま残し、タグのない段落には【了解·待标注】を付けます。タグは出題の重みを決めるため、`data/material.txt` に併合する前に学習目標に照らして人手で確認してください。スキャン版 PDF は事前に OCR が必要です。

## 主な機能

- **ローカル語彙検索**：bigram の出現回数、タイトルの加重、目次・要約ブロックの減点。標準ライブラリのみ。
- **TF-IDF 検索**：`--semantic`。こちらもオフラインで依存パッケージ不要。
- **ベクトル検索**：`--vector`。embedding をキャッシュします。初回は `pip install -e ".[vector]"` とモデルのダウンロードが必要です。
- **文単位の根拠**：検索結果に一致した原文の文と語面の重みが表示されます。Web UI で出典や根拠の行をクリックすると該当ブロックがハイライトされます。
- **評価**：24 問・4 分類の評価集（命中 / 拒答 / 溯源 / 出題）。
- **重み付き出題**：掌握の重みが最も高く、了解が最も低い設定です。
- **クエリの書き換え・要点まとめ・並列概念の分割検索**：単一の `retrieve_fn` 契約を通るため、どの検索モードでも効きます。
- **オフライン dry-run**：`--dry-run` で検索結果と組み立てたプロンプトを表示します。通信もキーも不要。`--vector` を付けても決定論的なスタブを使います。
- **Web UI と FastAPI**：3 つのタブと 6 つのエンドポイント、Swagger 自動生成。公開時はトークン認証と IP ごとのレート制限を設定できます。
- **資料の取り込み**：`--import` が PDF / Word / TXT に対応。生成されるのは草稿のみで、タグの手動確認が必要です。
- **118 件のオフラインテスト**、CI は Python 3.8 / 3.11 / 3.13 と ruff 静的検査。

## クイックスタート

```bash
git clone https://github.com/huiren789/exam-rag.git
cd exam-rag
python -m examrag -q "難度とは" --dry-run   # オフライン・キー不要
python -m examrag                             # 対話モード
```

実際にモデルを呼ぶ場合は `.env.example` を `.env` にコピーして `SILICONFLOW_API_KEY` を設定します。OpenAI 互換の別エンドポイントなら `EXAMRAG_BASE_URL` で切り替えられます。[デモ](https://examrag-demo.app.workbuddy.host/?sharecode=YTW7YFIS3R)は生成に WorkBuddy Cloud を使うのでキーは不要で、検索と出典はローカルのバックエンドが担当します。

## Web UI と HTTP API

```bash
pip install -e ".[api]"
python -m examrag.web    # http://127.0.0.1:8000
python -m examrag.api    # http://127.0.0.1:8000/docs
```

| メソッド | パス | 用途 |
| --- | --- | --- |
| GET | `/health` | ヘルスチェック（バージョン、ブロック数、キー設定の有無） |
| POST | `/retrieve` | ローカル検索のみ |
| POST | `/prompt` | 組み立てたプロンプトと検索結果（モデル呼び出しなし） |
| POST | `/agent` | 単ステップ判断：`retrieve` / `query` / `refuse` と軌跡 |
| POST | `/ask` | 質問。検索後にモデルを呼び、出典を付与 |
| POST | `/exam` | 掌握レベルで重み付けした出題 |

**公開前**：認証は既定で無効です。`EXAMRAG_API_TOKEN` を設定すると業務エンドポイントでトークン（Bearer / X-API-Key）が必要になり、`EXAMRAG_RATE_LIMIT=N` で IP ごとの制限をかけられます。キーとトークンは環境変数または `.env` からのみ読み、HTTP リクエストやレスポンスには含みません。完全な例は `examples/api_examples.txt`。

## 検索評価

**4 分類評価**（現行基準）：`examples/eval_cases.json` は 24 問（命中 10 / 拒答 6 / 溯源 4 / 出題 4）で、教材のみを根拠に注釈を付けています。

```bash
python -m examrag.evaluate --mode lexical --extended --ask offline --log examples/eval_run_offline.txt
python -m examrag.evaluate --cases examples/eval_cases_real6.json --mode lexical --extended \
  --ask real --max-tokens 128 --log examples/eval_run_real.txt
```

`--ask offline` は決定的スタブで「検索 → 拒答判定 → 根拠付与」の契約をモデルなしで評価します。`--ask real` は各問でモデルを呼びます。生成層の証拠は 4 分類を網羅する 6 問の実キー抽检です。指標・標本数・算出条件・逐次出力は[評価報告](examples/eval_report.md)、[オフライン記録](examples/eval_run_offline.txt)、[実キー記録](examples/eval_run_real.txt)を参照してください。

## 資料形式

1 段落に 1 つの概念を書き、各ブロックに 掌握 / 理解 / 了解 のタグを付けます。同梱資料は **117 個のブロック（111 個のタグ付きと 6 行の見出し）**で、第 1・2・4・5・6・7 章と章末のまとめ・練習を含みます。元の資料に第 3 章の本文ブロックはありません。

## 制限事項

- 既定は語彙一致です。言い回しの差は TF-IDF である程度吸収できますが、同義語レベルの検索には embedding が必要です。
- 根拠句は中国語の句読点を手がかりに切ります。非常に長い文や複数文にわたる記述は、位置がずれることがあります。
- 会話の文脈は保持しません。各質問が独立に検索します。権限 / テナント分離や差分インデックスもありません。
- PDF / Word / TXT の取り込みは草稿を生成するだけです。タグは手動で確認してください。
- HTTP API は既定で 127.0.0.1 にバインドします。公開時はトークン認証と IP ごとのレート制限を利用できます。
- 評価は検索層の小サンプルで、指標は同一条件での回帰比較用であり、成功率の推定ではありません。
- 回答の質は設定したモデルに依存します。実キー呼び出しの記録は `examples/real_run.txt`。既定のタイムアウトは 90 秒で、遅い場合は `EXAMRAG_TIMEOUT=180` と `EXAMRAG_MAX_TOKENS=256` を設定できます。
- キーを資料ファイルに書かないでください。信頼できない資料はプロンプトインジェクションになり得ます。

## Roadmap

- [x] 語彙検索、重み付き出題、クエリ書き換え、オフライン dry-run
- [x] 単体テスト、CI、4 分類評価、逐次ログ
- [x] Web UI、TF-IDF / embedding 検索、6 エンドポイントの FastAPI
- [x] 単ステップ三分岐の Agent ルーティングと軌跡
- [x] PDF / Word 取り込み（下書き生成と手動確認）
- [ ] 多段 Agent の軌跡 / ツール呼び出し評価
- [ ] バッドケースの自動分析とダッシュボード
- [ ] マルチターン文脈、権限 / テナント分離、差分インデックス

## ドキュメント

[移行ガイド](MIGRATION.md) · [中文完全版](README.md) · [English](README_en.md) · [設計判断](docs/adr) · [コントリビュート](CONTRIBUTING.md) · [変更履歴](CHANGELOG.md)

## ライセンス

[MIT](LICENSE) © 2026 huiren789
