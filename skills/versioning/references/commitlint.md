---
type: Guide
title: commitlintの導入
description: マージ方法と既存の規約に合わせて検査対象を選び、必要に応じて必須チェックを設定する。
---

## 検査対象を選ぶ

マージ後の履歴に残るメッセージと、リポジトリが規約を適用する範囲に合わせる。

| 検査対象 | 検査方法 |
| --- | --- |
| PR内のコミット | base SHAからhead SHAまでの各コミットを検査する。GitHubが検証用に作る仮のマージコミットは含めない。 |
| PRタイトルと本文を使うマージメッセージ | タイトル・空行・本文を一つのメッセージとして渡す。タイトルや本文の編集でも検査を更新する。 |

例えばスカッシュ後のメッセージだけに規約を適用するなら、途中のコミットの検査は省ける。commitlintは書式を検査し、設定によっては一部のメッセージを除外する。変更内容と破壊的変更の表記が一致するかは差分から判断する。[Conventional Commitsのガイド](conventional-commits.md)

## 既存設定とワークフロー

[同梱例](../assets/commitlint.yml)は両方を検査する。既存のジョブやランタイムを活かし、必要なステップを選ぶ。例では [`setup-bun`](https://github.com/oven-sh/setup-bun) でBun `1.4.4` を指定し、[`bunx`](https://bun.com/docs/pm/bunx) でCLIのバージョンも固定している。

```sh
bunx --bun --package @commitlint/cli@21.2.4 commitlint --default-config
```

[標準の設定探索](https://commitlint.js.org/reference/configuration.html)で `commitlint.config.mjs`、`.commitlintrc`、`package.json` などの設定を利用できる。[`--default-config`](https://commitlint.js.org/reference/cli.html) はルールが見つからない場合に内蔵の `@commitlint/config-conventional` を使う。既存の設定が外部プリセットやプラグインを参照する場合は、その依存関係を用意する。設定や依存の読み込み失敗を既定値で隠さない。

PRの文字列は環境変数経由で引用して渡す。PR由来の設定ファイルはコードを実行できるため、読み取り権限に絞り、シークレットや書き込み権限を持つジョブから分離する。

## commitlintを必須チェックにする

必須化も依頼された場合は、対象ブランチのルールと実際に報告されるチェック名・提供元を照合する。

- キューを使わない場合は、PRで報告される `commitlint` を直接指定できる。
- [マージキュー](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/configuring-pull-request-merges/managing-a-merge-queue)では `merge_group: checks_requested` にも必須チェックの結果が要る。同梱例はPR専用。例えば共通の集約チェックで、PRでは文面と製品の検証、キューではグループのhead SHAに対する製品検証を確認できる。

PRの文面だけを編集したときは、進行中の製品検証を取り消さないように `concurrency` の対象を分ける。検証結果を再利用できるのは対象のbase・head・テスト用マージSHAが一致する場合。マージ先の変更時は新しい組み合わせで検証する。

既存のチェックを置き換える場合は、必要なイベントで新しいチェックが動くことを確認してから切り替える。他の必須チェックを維持し、変更後の実効ルールを確認する。
