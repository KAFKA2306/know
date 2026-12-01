---
title: 人類の8つのボトルネックと一次資料
description: 人類の進歩を左右する8分野を、一次資料・測定指標・更新条件から追うための研究案内。
tags:
  - research
  - evidence
  - human-frontiers
type: knowledge
sources:
  - id: nia
    resource: https://www.nia.nih.gov/news
    title: National Institute on Aging research news
  - id: pubmed
    resource: https://www.ncbi.nlm.nih.gov/books/NBK25500/
    title: NCBI Entrez E-utilities
  - id: ctgov
    resource: https://clinicaltrials.gov/data-api/api
    title: ClinicalTrials.gov API
  - id: cdc-art
    resource: https://www.cdc.gov/art/php/national-summary/index.html
    title: CDC National ART Summary
  - id: cdc-notes
    resource: https://www.cdc.gov/art/php/nass/technical-notes.html
    title: CDC ART surveillance technical notes
  - id: optn
    resource: https://www.hrsa.gov/optn/data/data-reports
    title: HRSA OPTN data reports
  - id: optn-update
    resource: https://www.hrsa.gov/sites/default/files/hrsa/optn/optn-bod-mtg-summary-05212026.pdf
    title: OPTN May 2026 board meeting summary
  - id: faostat
    resource: https://www.fao.org/faostat/en/docs/redoc-static.html
    title: FAOSTAT API documentation
  - id: grace
    resource: https://grace.jpl.nasa.gov/
    title: NASA/JPL GRACE Tellus
  - id: usgs
    resource: https://api.waterdata.usgs.gov/docs/
    title: USGS Water Data APIs
  - id: usgs-transition
    resource: https://waterdata.usgs.gov/blog/api-waterservices-decom/
    title: USGS WaterServices retirement notice
  - id: fusion
    resource: https://www.energy.gov/fusion/office-fusion
    title: DOE Office of Fusion
  - id: iter
    resource: https://www.iter.org/project/road-iter
    title: ITER project milestones
  - id: superhot
    resource: https://arpa-e.energy.gov/news-and-events/news-and-insights/does-arpa-e-announces-30-million-advance-superhot-geothermal-baseload-power
    title: ARPA-E SUPERHOT program announcement
  - id: superhot-projects
    resource: https://arpa-e.energy.gov/sites/default/files/2026-11/SUPERHOT_Project_Descriptions_v2.pdf
    title: ARPA-E SUPERHOT project descriptions
  - id: ifr
    resource: https://ifr.org/ifr-press-releases/five-million-robots-now-operate-in-factories-globally
    title: IFR World Robotics 2026 release
---

# 人類の8つのボトルネックと一次資料

**整理日：2026年12月1日。状態：出典マップは作成済み、定期差分取得は未稼働。** 数値や新規発表をLLMで作らず、発表元の更新だけを機械的に検出し、人が一次資料を読んで採用する入口を定める。

## 判断

Knowの現行研究記事には、次の8分野を継続追跡する専用の出典・更新経路が見当たらなかった。Humanity Observatoryの設定はGoogle TrendsとXをトレンド入力にし、週次研究記録にはGitHub ReleasesとarXivが見えるが、これらは8分野の一次データ追跡になっていない。Humanity側は既存の創作ミッションを保ち、今回の資料を根拠候補として渡す範囲にとどめる。統合の実装はYT3 Item #33の共有main作業が終わるまで保留する。

出典の入口と公開日・更新形式を2026年12月1日に照合した。以下は情報源の地図であり、実時間監視・定期取得・Humanityへの配信がすでに動作しているという意味ではない。

## 分野別の一次資料

| ボトルネック | 追う一次資料と指標 | 更新の見方・適用範囲 |
| --- | --- | --- |
| 老化・健康寿命 | [PubMedの検索・取得API][^pubmed]で論文IDと発表日を追い、[ClinicalTrials.gov][^ctgov]で試験登録・状態・結果掲載を追う。[NIAニュース][^nia]は発見用の公式発表で、元論文・登録をたどる。 | 試験レコードは日次更新。新規PMID/NCT IDで差分を絞り、基礎研究や試験登録を人の寿命延伸の実証と同一視しない。 |
| 生殖年齢の制約 | [CDC National ART Summary][^cdc-art]。年齢層別のART周期、胚移植、妊娠・出生アウトカムを追う。 | 年次の米国ART統計。ARTの利用・成績を測る資料であり、自然妊娠の可能性や全世界の状況を代表しない。比較時は集計定義の変更も確認する。[^cdc-notes] |
| 臓器不足 | [HRSA/OPTNの全国・地域・州別データ][^optn]。臓器別の待機者、提供者、移植、待機リストからの除外を追う。 | HRSAの2026年5月会議資料は公開メトリクスダッシュボードが週次更新と説明。米国の供給・需要指標であり、待機者数だけで不足の原因や個人の待機期間を説明しない。[^optn-update] |
| 食料生産 | [FAOSTAT API][^faostat]。国・品目・年ごとの生産量と単収を追う。 | 国際比較の年次統計。対象国、品目、単位、改訂を保持し、生産量だけから栄養状態や食料アクセスを推定しない。 |
| 水資源 | [NASA/JPL GRACE Tellus][^grace]の全球水貯留量変化と、[USGS Water Data API v1][^usgs]の米国内観測地点・水質・流量・地下水時系列。 | GRACE全球格子は月次更新で広域変化を捉えるが、局所の取水量・水需要は示さない。USGSは米国内の高頻度観測を補う。API利用には匿名アクセス枠があり、無料キーは高いレート上限用。旧WaterServices系APIは2027年第1四半期の廃止予定なので、新規実装はv1を使う。[^usgs-transition] |
| 核融合 | [DOE Office of Fusionのロードマップ・計画][^fusion]と[ITERの工程・組立マイルストーン][^iter]。 | 発表された予算・計画・工程と、実験で測定された性能を別に扱う。計画上の目標や部品の搬入は、発電実証ではない。 |
| 超高温地熱 | [DOE ARPA-E SUPERHOT][^superhot]と採択案件の[プロジェクト概要][^superhot-projects]。 | 選定、契約・資金確定、現場試験、性能実証を段階別に記録する。2026年11月の発表は award negotiation 対象の選定で、資金交付の確約ではない。資料の定義では超高温条件は375°C超かつ22 MPa超。 |
| 身体労働の自動化 | [International Federation of Robotics World Robotics 2026][^ifr]。産業用ロボットの年次導入数と稼働台数を追う。 | 年次統計で、IFRはデータの発表元。工場ロボット導入数は身体労働全体、サービスロボット、雇用代替率を直接測らない。予測値と実績値を分ける。 |

## 0トークン差分処理

定期処理を実装するときは、API・RSS・配布データをTier 0で取得し、安定IDと公開日・更新時刻で差分を絞る。試験はNCT ID、OPTNは指標・対象期間、FAOSTATは国・品目・年、USGSは地点・パラメータ・観測時刻、案件は公式project IDを使う。公開元に更新がない周期は何も書かない。

取得失敗・認証不足・仕様変更は「更新なし」に置き換えず、最後に成功した状態を保持して停止する。更新があれば元のURL、公開日、対象期間、データ単位と取得日時をKnowの該当記事へ残す。新発表の意味や主張の採否は一次資料を読んで判断し、LLMを日常の取得・重複判定へ挟まない。

## 現在の未完了

このページで出典の地図と差分判定契約を定めた。**API取得器、更新カーソル、定期起動、Humanity Observatoryへの受け渡しはまだ設定していない。** yt3の共用mainはItem #33の稼働担当がいるため、書き込まない。Item #38で知識側の取得と、共有checkout解放後のHumanity接続を追跡する。

## 再確認条件

出典の仕様・更新頻度が変わったとき、指標の定義が変わったとき、または差分処理が実装されるときに更新する。特にUSGS APIのv1移行と2027年初頭の旧API停止は再確認する。国・地域を追加する際は、米国中心のCDC・HRSA・USGS指標を世界共通の傾向として扱わない。

[^nia]: [National Institute on Aging — News](https://www.nia.nih.gov/news)
[^pubmed]: [NCBI — Entrez E-utilities Quick Start](https://www.ncbi.nlm.nih.gov/books/NBK25500/) · [PubMed search RSS guidance](https://pubmed.ncbi.nlm.nih.gov/help/)
[^ctgov]: [ClinicalTrials.gov — API](https://clinicaltrials.gov/data-api/api) · [Terms and update frequency](https://clinicaltrials.gov/terms-conditions)
[^cdc-art]: [CDC — National ART Summary](https://www.cdc.gov/art/php/national-summary/index.html)
[^cdc-notes]: [CDC — ART surveillance technical notes](https://www.cdc.gov/art/php/nass/technical-notes.html)
[^optn]: [HRSA — OPTN Data Reports](https://www.hrsa.gov/optn/data/data-reports)
[^optn-update]: [OPTN Board of Directors — May 21, 2026 meeting summary](https://www.hrsa.gov/sites/default/files/hrsa/optn/optn-bod-mtg-summary-05212026.pdf)
[^faostat]: [FAOSTAT — API documentation](https://www.fao.org/faostat/en/docs/redoc-static.html)
[^grace]: [NASA/JPL — GRACE Tellus](https://grace.jpl.nasa.gov/)
[^usgs]: [USGS — Water Data APIs](https://api.waterdata.usgs.gov/docs/)
[^usgs-transition]: [USGS — WaterServices APIs retirement and migration](https://waterdata.usgs.gov/blog/api-waterservices-decom/)
[^fusion]: [U.S. DOE — Office of Fusion](https://www.energy.gov/fusion/office-fusion)
[^iter]: [ITER — Project milestones](https://www.iter.org/project/road-iter)
[^superhot]: [ARPA-E — SUPERHOT program announcement](https://arpa-e.energy.gov/news-and-events/news-and-insights/does-arpa-e-announces-30-million-advance-superhot-geothermal-baseload-power)
[^superhot-projects]: [ARPA-E — SUPERHOT project descriptions](https://arpa-e.energy.gov/sites/default/files/2026-11/SUPERHOT_Project_Descriptions_v2.pdf)
[^ifr]: [International Federation of Robotics — World Robotics 2026](https://ifr.org/ifr-press-releases/five-million-robots-now-operate-in-factories-globally)