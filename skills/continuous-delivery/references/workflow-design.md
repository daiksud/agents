---
type: Instruction
title: ワークフロー設計
description: GitHub Actionsで必須チェック、リリースバージョン、検証済み成果物の再利用を設計する。
---

## イベント別の構成例

| イベント | ワークフロー例 | 処理 |
| --- | --- | --- |
| `pull_request` | `pr.yml` | ビルド、lint、テストなどで変更を検証する（`screening`） |
| マージキューの `merge_group: checks_requested` | `merge-queue.yml` | グループのhead SHAで基本検証（`screening`）と候補成果物の検査（`inspection`）を行う |
| mainへの `push` | `push.yml` | 更新後の先端SHAに対応する検証済み成果物を再利用するか、生成・検査して配備する（`deployment`） |
| 手動起動の `workflow_dispatch` | `release.yml` | 配備済み機能を有効にする、または正式版を公開する（`release`） |

共通のステップにはComposite Action、ジョブ構成の共有には `workflow_call` が使える。

## アクションの入出力

- `uses: ./.github/actions/...` はcheckoutしたrefのファイルを実行する。特権ジョブでは[コードの信頼境界](hardening.md)に注意する。
- 少量の値はoutputs、ジョブをまたぐファイルは成果物で渡す。パスの出力だけではファイルは移らない。
- 再利用可能なワークフローへのシークレット転送は必要なものに限定する。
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
- ジョブの結果を集約する場合は対象を直接 `needs` に含め、上流の失敗・スキップも判定できる状態関数を `if` に含める。別ワークフローならSHA、発行元、対象runとその最新結果を照合する。必須のジョブやマトリクスの失敗・キャンセル・空のマトリクス・想定外のスキップを成功扱いせず、`continue-on-error` で必須検証の失敗を隠さない。
- path・branchフィルターで必須チェックが起動せず待機し続ける構成を避ける。別用途のワークフローで同じ必須チェック名を使わない。チェック名を変更するときは置き換え先が必要なイベントで動くことを確認してから保護設定を切り替える。

## リリースバージョン

リリースバージョンは採用したコミット規約と履歴から自動計算し、次の条件を守る。

- 同じリリース系列では、番号の計算からタグ作成・公開までを直列化する。対象のmainのSHAを固定し、採用した規約に必要な履歴とタグを揃えて、成果物の再利用判定前に計算する。計算結果を手動入力で上書きしない。
- 履歴不足や解析失敗ではリリースを停止する。解析が成功して更新不要と判定した場合は、新しいタグやGitHub Releaseを作らない。更新不要でも各pushのデプロイと配備済み機能の公開切り替えは行える。
- 採用したコミット規約をPRで検査する。例えば[Conventional Commits](https://www.conventionalcommits.org/en/v1.0.0/)から[Semantic Versioning](https://semver.org/spec/v2.0.0.html)の更新幅を決める場合は、変更の種類と破壊的変更の記載が実際の変更に合うか確認し、Squash後のメッセージにも残す。

公開済みの版やタグの参照先は上書きしない。GitHub Releaseの新規タグは選択したmainのSHAに固定し、既存タグはそのSHAを指すことを確かめる。公開用のメタデータだけが変わる場合は検証済みのファイルを使える。埋め込むバージョンを変える場合は、その版でビルドし直して検査する。

## 成果物の受け渡し

- mainへの各pushで、[pushイベント](https://docs.github.com/en/webhooks/webhook-events-and-payloads#push)の `github.event.after` が各回の先端SHAを示す。3コミットをまとめてpushした場合は最後のSHAだけ、3回に分けてpushした場合は各回の先端SHAを配備する。
- 検査したファイルのハッシュと生成元のSHA、バージョン、OS・アーキテクチャなどのビルド条件を対応付ける。別runで使う場合は、リポジトリ、ワークフロー、イベント、run ID、実行回、成果物IDで検査結果を追えるようにし、保持期間を再利用の時期に合わせる。
- `download-artifact` で別runから取得する場合は、対象の `actions: read` 権限を持つ `github-token` と `run-id` を渡し、別リポジトリなら `repository` も指定する。配備・公開するファイルが検査済みのものと一致するかハッシュで照合する。

## 成果物の再利用条件

対象のmainのSHA・バージョン・ターゲットを確定し、信頼するリポジトリでのpushまたはマージキューの検証と成果物を対応付ける。最新の再実行の失敗を過去の成功で補わない。キューの有効化、PR単独の成功、キャッシュの存在だけでは検証を省略できない。

キューで作った成果物を統合後に再利用する場合は、グループのhead SHAと統合後のSHAを照合する。異なる場合はソースツリーに加え、SHA・タグ・履歴から求める値を含むビルド入力の同一性を確かめる。生成元SHAは実際の値を残す。

ビルドとテスト（`screening`）、生成した成果物の検査（`inspection`）の両方を次の基準で扱う。

| 対象実行と成果物の状態 | push・releaseの処理 |
| --- | --- |
| 対象が一致し、必要な検証が成功し、検査した成果物を取得・照合できる | 成果物を再利用し、今回の `screening` と `inspection` を省略 |
| 該当runがないと確認できた、または成功済みrunの成果物が欠落・期限切れ・対象不一致・破損 | 理由を警告に残し、対象SHAから両フェーズを実行 |
| 対象runが失敗・キャンセル・待機中・実行中、または必須検証が未完了 | デプロイ・リリースを停止 |
| API障害・権限不足などで実行元や検証結果を確定できない | デプロイ・リリースを停止 |

成果物の配備・公開は、再利用判定と成果物の照合が成功したか、今回の両フェーズが成功した場合だけ実行する。ジョブの `if` に `!cancelled()` と各経路の成功条件を明記し、再利用による意図したスキップだけを許可する。展開・公開の直前にも選択した成果物を照合する。

配備済み機能の公開を切り替えるときは、対象環境にある成果物と公開する機能を確認する。デプロイと同時に公開する場合は、同じ検証済み成果物を使う。
