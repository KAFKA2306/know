---
title: "Mission 7: 人類観測所・yt3の形式と実験成果注釈"
description: 公開・観測結果を安定IDと一次出典で結び、比較条件、欠損、解釈を追記できる記録契約。
tags:
  - research
  - evidence
  - human-frontiers
  - experiment
type: knowledge
sources:
  - id: note
    resource: https://note.com/uki_profit/n/n02299eeb0900
    title: botterのAIエージェント活用状況まとめ
  - id: policy
    resource: https://github.com/KAFKA2306/kafstyler/commit/98c6e78a62778b0702c9ae9918cf3e78f9ee7880
    title: "policy: ground self-improvement decisions in observed outcomes"
  - id: grafana
    resource: https://x.com/supermomonga/status/2113202628641345780
    title: Grafana outcome annotation example (self-reported)
  - id: schema
    resource: https://github.com/KAFKA2306/know/blob/main/ontology/experiment-outcome.schema.json
    title: Experiment outcome record JSON Schema
---

# Mission 7: 人類観測所・yt3の形式と実験成果注釈

**整理日：2026年12月2日。状態：Know側の記録契約を設計。API取得、定期起動、Humanity Observatory連携、yt3実装は未着手。** yt3の共有checkout、タイマー、公開経路は変更しない。進行中のItem #33と所有者判断待ちの#34を止めない。

## 判断

フォーマットや制作施策を成果につなげて判断するには、出した動画・実験の版、比較対象、露出期間、取得元を一つの記録からたどる必要がある。レコードは成果の良し悪しを先に決めず、観測・報告・解釈を分ける。数値や主張を生成して補わず、取得不能・非公開・未計測は欠損として記録する。

UKIのnote記事は、2026年9月1日から11月28日までのX投稿を集めた本人報告中心の調査で、商材らしい投稿を著者の経験で除外し、真偽を保証しないと明記する。記事に埋め込まれた一例は、市場データ・bot取引イベントをデータレイクに保存し、可視化用データをInfluxDBとGrafanaに置き、Grafana上で施策と結果を注釈する実装の自己報告である。元投稿の後半は省略表示されている。この例は計測と判断を結ぶ設計上のヒントであり、掲載された収益報告や一般化できる効果の独立検証ではない。[^note] [^grafana]

Kafstylerの2026年11月30日コミットは、自己改善を現状維持と比較し、実利用結果と独立した根拠で能力の喪失、移行・運用費用、目的への純寄与を判断する方針を追加した。改善効果が未確認なら実証済みとしない。総合値だけで既存能力の劣化を隠さず、事前に定めた比較と反証条件を記録する。[^policy]

## レコード契約

機械可読レコードの正本スキーマは[`ontology/experiment-outcome.schema.json`](https://github.com/KAFKA2306/know/blob/main/ontology/experiment-outcome.schema.json)。対象システムのIDを推測で埋めず、解決できない項目は `null` として `data_gaps` に理由を残す。[^schema]

| 項目 | 記録するもの |
| --- | --- |
| 対象ID | `product_id`、プラットフォームの不変`channel_id`、`format_id`と`format_version_id`、`experiment_id`と`experiment_version_id`。版を変えたら新しい版IDを発行する。 |
| 公開・観測 | 公開先の`publication_id`（例：動画プラットフォームID）、`published_at`、`observed_at`、`recorded_at`をISO 8601で別々に記録する。 |
| 仮説と変更 | `hypothesis`、実際に変えた一変数または明示した変更集合を`changed_variable`へ記録する。実施前に確定できないなら不明とする。 |
| 比較条件 | 対照群・過去基準・マッチした比較群の`kind`と`reference_id`、対象期間と説明。比較対象がなければ`none`と理由を記録する。 |
| 標本・窓 | `sample.n`、標本単位、露出量と単位、分母定義、各指標のmeasurement window開始・終了を記録する。 |
| 指標 | 安定した`metric_id`、値、単位、分子・分母があれば両方、取得元URL・公開時刻・取得時刻・位置を記録する。 |
| 解釈 | 交絡、データ欠損、解釈、確信度を保持し、観測値と因果主張を区別する。 |

### 追記・差分規則

- 成果は追記専用のJSONL等で保存し、`record_id`を一意にする。既存レコードを書き換えず、訂正・追加取得・窓の完了は新しいレコードとして追記する。
- 新レコードは訂正・継承元を`supersedes`で指す。異なるmeasurement windowや異なる公開物は別レコードにする。安定した対象・実験IDを使い、最新の観測値だけで過去版を上書きしない。
- 生ソースのURL、公開日時、取得日時、必要なら箇所とSHA-256を保存する。指標の出典が資料全体と異なる場合は、指標ごとにも直接ソースを付ける。
- 取得失敗は「更新なし」やゼロにしない。最後に確認できたレコードを保持し、失敗・取得時刻・エラー分類を別イベントで残す。秘密情報、個人情報、未公開YouTube Analyticsを公開側へ複製しない。
- 異なるチャンネル、フォーマット版、期間、標本定義を単純比較しない。季節性、流入源、動画尺、サムネイル、配信面、公開後の経過時間などの交絡を記録し、短期の変化だけで因果を断定しない。

## 受け入れ・再確認

設計の次段階では、Item #33の共有main作業終了とItem #34の所有者判断を待って、YT3側で正規のAnalytics取得経路、権限、ID解決、保存場所を確認する。小さな実験一件で収集・追記・読み戻しを行い、source URL、対象ID、公開日、計測窓、分母が再現できることを確認してから定期運用を提案する。比較可能な標本と出典がない項目は`UNVERIFIED`のままにする。

再確認条件は、YT3側のcollector設計・ID契約が確定したとき、YouTube Analytics取得仕様や指標定義が変わったとき、または初回の実記録でスキーマの欠落が判明したとき。

[^note]: [UKI・botterのAIエージェント活用状況まとめ](https://note.com/uki_profit/n/n02299eeb0900)（2026年11月30日公開）。著者の選別したX投稿の調査であることと、投稿内容の真偽を保証しない旨を本文で明記。
[^grafana]: [おもしろフラッシュトレード倉庫のX投稿（2026年10月22日）](https://x.com/supermomonga/status/2113202628641345780)。note記事内に埋め込まれた投稿。Xからの独立取得・成果検証は未実施。
[^policy]: [Kafstyler commit 98c6e78](https://github.com/KAFKA2306/kafstyler/commit/98c6e78a62778b0702c9ae9918cf3e78f9ee7880)（2026年11月30日）。`adjudicate`、`autocatalyze`、`disprove`に観測成果・費用・既存能力維持に関する判断条件を追加。
[^schema]: [Know experiment outcome JSON Schema](https://github.com/KAFKA2306/know/blob/main/ontology/experiment-outcome.schema.json)。
