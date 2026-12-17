---
type: Instruction
title: ワークフロー設計
description: GitHub Actionsで必須チェック、リリースバージョン、検証済み成果物の再利用を設計する。
---

## アクションの入出力

- `uses: ./.github/actions/...` はcheckoutしたrefのファイルを実行する。特権ジョブでは[コードの信頼境界](hardening.md)に注意する。
- 少量の値はoutputs、ジョブをまたぐファイルは成果物で渡す。パスの出力だけではファイルは移らない。
- ランナーとシェルは対象のOS、必要な機能、実行時間に合わせる。Composite Action内の `run` には `shell` を明示する。

## 必須チェック

PRのマージ先が変わったら、新しいbaseとheadの組み合わせを検証する。`pull_request` の `edited` を含めて起動する場合、`github.event.action != 'edited' || github.event.changes.base != null` でマージ先変更とタイトル・本文だけの編集を区別できる。[PR編集時のペイロード](https://github.com/octokit/webhooks/blob/main/payload-schemas/api.github.com/pull_request/edited.schema.json)

[マージキュー](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/configuring-pull-request-merges/managing-a-merge-queue)ではPRに加え `merge_group: checks_requested` でも必須チェックを報告する。イベント別に検査内容が違う場合は、同じ名前・発行元の集約チェックを使える。次はPRの文面も検査し、キューで成果物を作る例。

| イベント | 集約チェックの成功条件の例 |
| --- | --- |
| PRの作成・再開・コミット追加・マージ先変更 | 最新のタイトル・本文とコミットの `commitlint`、対象baseとheadを組み合わせた製品検証が成功 |
| PRタイトル・本文だけの編集 | 最新の文面で `commitlint` が成功し、同じbase・head・テスト用マージSHAでの製品検証の成功を確認できた |
| `merge_group: checks_requested` | グループのhead SHAでビルド・テストと成果物の検査・保存が成功 |

- 編集で製品検証を省く場合、[進行中の検証を取り消さず](efficiency.md#同時実行)、同じ対象の最新結果を使う。[スキップしたジョブ](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-jobs-with-conditions)の成功表示で必須検証を置き換えない。
- ジョブの結果を集約する場合は対象を直接 `needs` に含め、上流の失敗・スキップも判定できる状態関数を `if` に含める。別ワークフローならSHA、発行元、対象runとその最新結果を照合する。必須のジョブやマトリクスの失敗・キャンセル・想定外のスキップを成功扱いしない。
- path・branchフィルターで必須チェックが起動せず待機し続ける構成を避ける。チェック名を変更するときは置き換え先が必要なイベントで動くことを確認してから保護設定を切り替える。

## リリースバージョン

バージョンが成果物の内容に影響する場合は、ビルドや再利用の判定前に対象SHAとバージョンを確定する。コミット履歴から自動計算する場合は、採用した規約に必要な履歴とタグを揃え、履歴不足や解析失敗を「更新なし」と区別する。

例えば[Conventional Commits](https://www.conventionalcommits.org/en/v1.0.0/)の記録から[Semantic Versioning](https://semver.org/spec/v2.0.0.html)の更新幅を決める場合、Squash後のメッセージにも破壊的変更の情報を残す。

公開済みの版やタグの参照先は上書きしない。GitHub Releaseで既存タグを使う場合は、タグが対象SHAを指すことを確かめる。公開用のメタデータだけが変わる場合は検証済みのファイルを使える。埋め込むバージョンを変える場合は、その版でビルドし直して検査する。

## 成果物の受け渡し

- pushごとに配備する構成では、[pushイベント](https://docs.github.com/en/webhooks/webhook-events-and-payloads#push)の `github.event.after` が各回の先端SHAを示す。複数コミットをまとめてpushした場合も対象はその最後のSHAになる。
- 検査したファイルのハッシュと生成元のSHA、バージョン、OS・アーキテクチャなどのビルド条件を対応付ける。別runで使う場合は、リポジトリ、ワークフロー、イベント、run ID、実行回、成果物IDで検査結果を追えるようにし、保持期間を再利用の時期に合わせる。
- `download-artifact` で別runから取得する場合は、対象の `actions: read` 権限を持つ `github-token` と `run-id` を渡し、別リポジトリなら `repository` も指定する。配備・公開するファイルが検査済みのものと一致するかハッシュで照合する。

## 成果物の再利用条件

対象に対応する信頼できる実行元で必要な検証が成功し、成果物を照合できた場合に限り、重複する処理を省ける。キャッシュは検査結果の証拠にはならない。

キューで作った成果物を統合後に再利用する場合は、グループのhead SHAと統合後のSHAを照合する。異なる場合はソースツリーに加え、SHA・タグ・履歴から求める値を含むビルド入力の同一性を確かめる。生成元SHAは実際の値を残す。

成果物が期限切れ、破損、対象不一致などで使えなければ、対象SHAから生成して検査できる。必須検証の失敗・キャンセル・未完了・結果不明を過去の成功で補わず、必要な検証が成功した経路だけで配備・公開する。
