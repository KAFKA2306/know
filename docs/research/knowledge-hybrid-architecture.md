---
type: knowledge
description: "Knowの時間付き知識イベントを追記保存し、出典と有効期間を保ったまま決定的に検索する契約。"
tags:
  - research
  - knowledge-infrastructure
---

# Lightweight Hybrid 知識基盤

## 判断

Item #49ではNeo4j Graphitiを保留し、ローカルGit上の追記型イベント台帳と決定的な検索・検証を採用する。OrcaとGitHubは任意の参照・搬送アダプターであり、正本はローカルGitに置く。Markdown記事は引き続き`docs/**/*.md`を正本とし、時間付きの構造化イベントは`data/knowledge_events.jsonl`を正本とする。どちらも別用途の正本であり、生成物を第二の正本にしない。

今回の評価では、既存Orca履歴検索が6問を3.8〜66.3 ms、推論0 tokenで再発見した。一方、評価環境にはNeo4j、Nomic埋め込み、BGE rerankerの実行資産がなく、KAFKA2306/graphitiのPR #19はclosed / unmergedだった。GraphitiのE2E、資源、遅延、日本語訂正精度は未測定で、改善を示す比較証拠がない。Orcaの数値はOrca検索の実測であり、このKnow CLIのベンチマーク値ではない。[^item49]

## 保存契約

各JSONL行は独立したイベントで、形式は`ontology/knowledge-event.schema.json`が定義する。`id`は安定かつ一意、`subject`は正規化した小文字の階層キー、`claim`は短い主張、`status`はイベントの状態、`valid_from` / `valid_until`は主張の有効期間を表す。`valid_until: null`は終了時点が未設定であることを表す。

訂正は既存行を編集せず、新しい行を末尾に追加する。新しいイベントの`supersedes`に置換する古いイベントのIDを記録する。`recorded_at`は記録時刻、`verified_at`は独立に確認した時刻であり、検証していない主張は`verification_status: "unverified"`と`verified_at: null`を組にする。会話の発言だけを一次出典のように記録しない。会話履歴にしか根拠がなければ、履歴由来と明記して未検証にする。

`source`は空でない文字列または文字列配列で、一次URL、Git commit、リポジトリ内パス、実行結果の検証済みレシートを記す。正本が一時ファイルの場合はその一時性も明記する。日付のみの値はUTCの午前0時として比較し、タイムスタンプはUTCオフセット必須とする。状態遷移を後から書き換えず、履歴行の状態と`supersedes`関係を両方残す。

## 決定的な検証と検索

```bash
task hybrid:validate
task hybrid:query -- --subject yt3/byosan/cadence --as-of 2026-12-02 --json
task hybrid:query -- --q "Byosan daily 07:00" --as-of 2026-12-02 --json
task hybrid:query -- --subject yt3/byosan/cadence --include-history --json
```

`scripts/knowledge_hybrid.py`はPython標準ライブラリと既存の`jsonschema`だけを使い、イベントを走査する。SQLite、常駐サービス、GPU、LLM推論、追加ネットワーク接続は使わない。検証は必須フィールド、重複ID、参照切れ、循環、ISO日時、有効期間、検証状態と時刻の不整合を失敗扱いにする。

通常の検索は`as-of`時点でまだ有効になっていないイベント、`active`以外のイベント、同時点までに有効になった後継イベントからsupersedesされたID、期限切れイベントを除く。将来に有効になる訂正は、それより前の`as-of`検索結果を変えない。`--include-history`は置換済み・期限切れを含む履歴を表示する。どちらも未来の`valid_from`を表示しない。結果には主張、期間、出典、検証状態と`verified_at`を含め、未検証記録を検証済みと誤認させない。

## 初期イベントと評価限界

初期データはItem #49の評価報告とKnow内のスキーマ・規則から作成した。Byosanの旧cadence `58ade084` は新cadence `0dc4f5d`に置き換えた。12月2日のShorts公開状態、Bonsai 2.5のハーネス比較、`2511youtuber`の退役状態は評価報告が過去の会話履歴を根拠としており、ライブ検査していないため未検証である。VRAM 9,000 MiB gate、Knowスキーマの現状、Graphitiの採否は報告内で確認済みとして記録されている。個々の出典と検証状態は台帳に保持する。

検索の回収成功は主張の正確性を意味しない。6問のうちQ2〜Q4は独立したライブ証跡ではなく、Q6は訂正処理そのものの実験ではなかった。この台帳の検証可能性と将来の訂正チェーンは本リポジトリでテストするが、外部サービスや別プロジェクトの記載をライブ検証したとは扱わない。

## 動的知能配分の記録例

2026年12月2日、Kafstylerは固定モデル・役割対応ではなく、仕事の目的・受入条件・資源範囲と進捗に応じてモデルと実行担当を動的に選び、チェックポイントを残して引き継ぐ規則を採用した。この判断と適用条件はイベント `kafstyler-dynamic-intelligence-allocation-2026-12-02` として `data/knowledge_events.jsonl` に記録している。[^kafstyler-allocation]

Antigravity `/swarm` の待機・モデル切替・枠枯渇時の停止動作は確認できるが、別ハーネス間の枯渇前自動引き継ぎは同ページで確認できない。枯渇前の移譲はプラットフォームの暗黙動作に頼らず、明示したKafstyler・調整役の規則に従う。[^antigravity-swarm]

## Graphiti採否を再検討する条件

次の4条件をすべて、同一の6問・同一のソース断面・同一の時点で実測できた場合に限り、Graphiti採否を覆す。

1. Bonsai 2.5のstructured extractionと日本語訂正で、旧値の`invalid_at` / `valid_until`と新値の`valid_at`を正しく表現し、6問すべてでbaselineより正確かつ出典付きで返す。過去値を現行値として返す失敗は0件。
2. Neo4j、embedding、rerankerを含む一回のsetupについて、コンテナーサイズ・起動時間・RAM・add_episode/search遅延・各LLM/API callとtoken・GPUピークを記録し、baselineを上回る成果とOwnerの許容範囲内の継続費用を示す。
3. exact dependency/model/licenseを固定し、remote proprietary endpointなし、sudoなしで動き、yt3のVRAM gateと共存することを確認する。
4. 一時DBと一時コーパスだけで先に試し、source URL/commitと戻し方を保存する。合格するまでは既存正本に接続しない。

### 出典

- Item #49評価報告（2026-12-02、読み取り専用入力）: `/tmp/item49-graphiti-eval/report.md`。測定値、未測定項目、比較条件、4つの再検討条件。[^item49]
- Knowのknowledge metadata schema: `ontology/knowledge.schema.json`と[記事・出典規則](../rules.md)。
- 機械可読イベント契約: `ontology/knowledge-event.schema.json`。

[^item49]: Item #49評価報告 `/tmp/item49-graphiti-eval/report.md` の記載。Q2〜Q4の過去会話由来の事実は本記事でも未検証として区別する。
[^kafstyler-allocation]: [Kafstyler canonical commit `e56f206`](https://github.com/KAFKA2306/kafstyler/commit/e56f2068a3adf853156864398321865074d5e298)。
[^antigravity-swarm]: [Antigravity `/swarm` docs](https://antigravity.google/docs/swarm/)（待機、モデル選択、枠枯渇時の挙動）および[利用枠の説明](https://antigravity.google/docs/plans/)（利用可能容量に応じた制限）。
