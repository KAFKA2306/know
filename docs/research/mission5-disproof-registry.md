---
title: "Mission 5: ❌不成立・再提案不要レジストリ"
description: 同じ条件の再試行を抑える観測済み失敗と未実行状態の記録。新証拠による再開条件を残す。
tags:
  - research
  - evidence
  - disproof
type: knowledge
sources:
  - id: note
    resource: https://note.com/uki_profit/n/n02299eeb0900
    title: botterのAIエージェント活用状況まとめ
  - id: policy
    resource: https://github.com/KAFKA2306/kafstyler/commit/98c6e78a62778b0702c9ae9918cf3e78f9ee7880
    title: "policy: ground self-improvement decisions in observed outcomes"
  - id: case-report
    resource: "Owner-supplied case list in Orca dispatch task_9426579142b1, 2026-12-02; supporting run URLs/logs not supplied"
    title: Reported failure and dormant-state cases
  - id: item49
    resource: "/tmp/item49-graphiti-eval/report.md (read-only evaluation input, 2026-12-02)"
    title: Item #49 Graphiti and Lightweight Hybrid evaluation
---

# Mission 5: ❌不成立・再提案不要レジストリ

**整理日：2026年12月2日。状態：ケース名と分類を登録。元ログ・run URLが未提示のため、独立再検証と実測条件の補完は未完了。** 「再提案不要」は同じ条件のまま再提案しないという意味で、恒久禁止や証拠による更新の禁止ではない。

## 判断

利用者から渡された五件を、再試行候補の記録に正規化した。OpenCode、OMP、Claude Code、Gemini Canvasの四件は失敗が観測されたものとして扱うが、この更新では実行ログや対象バージョン等の一次証跡を取得できなかった。Graphitiは`NEO4J_PASSWORD`がないため休止・利用不能という状態であり、接続試験の失敗を観測したとは記録しない。各行の出典は依頼に含まれたケース一覧で、末尾に記録した。[^case-report]

note.comの記事はX上の自己申告と著者の選別に基づく観察で、収益・効果の証明ではない。Kafstyler commit `98c6e78`の方針に沿い、反証可能な条件を残し、現在の環境の実測なしに新しい採用判断へ進めない。[^note] [^policy]

## 登録ケース

| Stable ID | 観測状態 | 現時点の証拠と範囲 | 同条件で再提案しない理由 | 再開・判定を覆す条件 |
| --- | --- | --- | --- | --- |
| `opencode-timeout-150s` | 観測済み失敗（報告） | タスク依頼に「150秒超timeout」とある。試行回数、OpenCode版、モデル、プロンプト、ログURLは未提示。 | 同じ環境・同じ入力・同じ時間上限で再提案しても既知のtimeoutを繰り返すだけ。 | timeout設定または処理を変えた証跡を保存し、同一固定タスクが完了すること、または別環境での反復成功・時間実測を提示する。 |
| `omp-bun-1.3.9-crash` | 観測済み失敗（報告） | 依頼にOMP/Bun 1.3.9のcrashとある。スタック、OS、正確なコマンド、再現回数、ログURLは未提示。 | Bun 1.3.9で同じ起動経路を再提案しない。 | OMP/Bun/依存の変更を識別し、固定コマンドの起動・完了ログでcrashが解消したと確認する。 |
| `claude-code-http500-jinja` | 観測済み失敗（報告） | 依頼にClaude CodeのJinja関連HTTP 500とある。モデル/API、リクエストID、時刻、レスポンス本文は未提示。 | 同じリクエスト・ルートで再提案しても500を繰り返す可能性がある。 | バージョン・設定または上流ルートを識別し、同じ固定プロンプトを再実行してHTTP成功と期待した完了結果を記録する。 |
| `graphiti-dormant-no-neo4j-password` | 未実行・設定不足 | 依頼では`NEO4J_PASSWORD`が未設定。Neo4jへの接続実行・認証失敗の証拠はない。秘密値は記録しない。 | 認証値なしでは接続不能なので、導入・動作不良と評価する段階にない。 | OwnerがSecretRef等の保護されたローカル設定を行い、秘密値をログせずにGraphiti health checkと実際のread/writeを検証する。 |
| `gemini-canvas-links-2-3-7` | リンク失敗（報告） | 依頼にはGemini Canvasのリンク#2/#3/#7がbrokenとある。各URL、アクセス主体、HTTP/画面結果、対象成果物は未提示。 | 同じ壊れたリンクを提示し直さない。リンク切れだけからサービス全体の障害とは推定しない。 | 3リンクそれぞれについて、修正後のリンクが想定したCanvasを開き、権限のある利用者が内容を確認できた記録を残す。 |

## Graphiti capture: Item #49 の採否 — Lightweight Hybridを採用

**判断日:** 2026-12-02

**採否:** Neo4j Graphitiは延期・スキップし、追記型のLightweight Hybridを採用する。

**目的:** 複数モデル・セッション・時点にまたがって最新の目標・仕様・判断を保ち、古い判断の誤用と説明の繰り返しを減らす。

Item #49では既存Orca履歴検索が6問を3.8〜66.3 msで返し、LLM推論は0 tokenだった。これはOrca検索の測定値であり、情報の独立検証や正確性6/6を示さない。Q2のShorts公開状態、Q3のハーネス比較、Q4の退役依存関係は過去の会話記録で、ライブ確認されていない。[^item49]

評価時の`KAFKA2306/graphiti`環境にはNeo4j、Nomic埋め込み、BGE rerankerの実行資産がなく、別リポジトリ`KAFKA2306/graphiti`のPR #19 (`80defed2`) はclosed / unmergedだった。GraphitiのE2E、資源、add_episode/search遅延、日本語訂正精度、LLM/API call数は未測定であり、0とは扱わない。現時点で既存検索を上回る改善根拠はない。

ローカルGitを正本として、出典・有効期間・確認時刻を必須にした追記型イベント台帳を追加する。検索と検証は決定的・0 tokenで実行し、OrcaとGitHubは任意アダプターに留める。過去の`graphiti-dormant-no-neo4j-password`行は当時の未実行状態を保持し、今回の評価を新しい採否判断として追記した。実装契約は[Lightweight Hybrid知識基盤](knowledge-hybrid-architecture.md)を参照。

### Graphiti採否を覆す条件

同じ6問・同じソース断面・同じ時点で、次の4条件をすべて実測できた場合に限り結論を再検討する。

1. Bonsai 2.5のstructured extractionと日本語訂正で、旧値の`invalid_at` / `valid_until`と新値の`valid_at`を正しく表現し、全6問でbaselineより正確かつ出典付きで返す。過去値を現行値として返す失敗は0件。
2. Neo4j、embedding、rerankerを含む一回のsetupで、container size/startup/RAM、add_episode/search latency、各LLM/API callとtoken、GPU peakを記録する。baselineを上回る成果とOwnerの許容範囲内の継続費用を示す。
3. exact dependency/model/licenseを固定し、remote proprietary endpointなし、sudoなしで動き、yt3のVRAM gateと共存することを確認する。
4. 一時DBと一時コーパスだけで先に試し、source URL/commitと戻し方を保存する。合格するまでは既存正本に接続しない。

## 出典と追記規則

- 行の観測事実の出典は、この作業依頼に含まれたケース一覧（2026年12月2日）に限る。Item #41はOrcaのPuff itemでありGitHub issueではない。依頼には実行ログ・キャプチャ・外部URLが含まれていないため、**表の分類は依頼記載の報告を転記したもので、独立再現した実測ではない。**
- 各行に`observed_at`, `environment`, `version`, `input/run_id`, `result`, `evidence_url`が揃った一次証跡を追記できるまで、失敗の一般化・原因帰属・確信度の引上げはしない。日付や詳細を推定で補わない。
- 新証拠が条件を満たしたら元行を消さず、同じstable IDに追記イベントを作って、追加証拠、検証者、時刻、比較条件、結論変更を記録する。解消済み・条件付き再開・観測範囲を限定した訂正を明記する。
- 秘密情報はレジストリにも出典にも保存しない。NEO4J_PASSWORD等の値ではなく、設定済み/未設定の状態、秘密参照名、検証結果のみ記録する。

## 再確認

各ケースの上記再開条件が満たされたときに再確認する。外部ツールの名称変更や新バージョンだけでは旧観測を消さないが、条件が変わった新しい実験の提案を妨げない。

[^note]: [UKI・botterのAIエージェント活用状況まとめ](https://note.com/uki_profit/n/n02299eeb0900)（2026年11月30日公開）。自己申告されたX投稿を著者が選別して集計し、真偽を保証しないと説明。
[^policy]: [Kafstyler commit 98c6e78](https://github.com/KAFKA2306/kafstyler/commit/98c6e78a62778b0702c9ae9918cf3e78f9ee7880)（2026年11月30日）。実利用結果と独立根拠、比較対象、費用、既存能力、明示した再評価条件を判断に含める。
[^case-report]: 出典は本件の依頼に記された5ケース（Orca dispatch task_9426579142b1、2026年12月2日）。Item #41の実行ログ・画像・外部URLは渡されておらず、この記録を独立に再現したものではない。
[^item49]: Item #49 evaluation report (2026-12-02), read-only input `/tmp/item49-graphiti-eval/report.md`. The report gives Orca's internal search `durationMs`, labels Q2-Q4 as conversation history, and states that the Graphiti runtime metrics were not measured.
