---
type: Guide
title: commitlintの導入
description: PR内の各コミットと最終メッセージを検査し、必要に応じて必須チェックを設定する。
---

## PRの検査対象

PRの作成・再開・コミット追加・編集のたびに、マージ方式にかかわらず次の両方を検査する。導入先に異なる検査範囲が明記されている場合だけ、その規約に合わせる。

| 検査対象 | 検査方法 |
| --- | --- |
| PR内のコミット | base SHAからhead SHAまでの各コミットを検査する。GitHubが検証用に作る仮のマージコミットは含めない。 |
| PRタイトルと本文を使うマージメッセージ | タイトル・空行・本文を一つのメッセージとして渡す。タイトルや本文の編集でも検査を更新する。 |

PR本文のHTMLコメントは、利用者の設定や標準の除外条件にかかわらず、commitlintとは別のステップで検査する。Devin Reviewがバッジの前後に追加する `<!-- devin-review-badge-begin -->` と `<!-- devin-review-badge-end -->` だけを、この順で1組まで許可する。ほかに `<!--` があれば検査に失敗する。バッジ内やコード例のコメント、閉じていないコメントも対象になる。PRの作成・更新前にテンプレートの案内などを削除する。

commitlintは書式を検査し、設定によっては一部のメッセージを除外する。変更内容と破壊的変更の表記が一致するかは差分から判断する。[Conventional Commitsのガイド](conventional-commits.md)

## 既存設定とワークフロー

[同梱例](../assets/commitlint.yml)は両方を検査する。既存のジョブやランタイムを使う場合は、起動イベントと検査範囲の不足を補う。例では [`setup-bun`](https://github.com/oven-sh/setup-bun) でBun `1.4.4` を指定し、[`bunx`](https://bun.com/docs/pm/bunx) でCLIのバージョンも固定している。

```sh
bunx --bun --package @commitlint/cli@21.2.4 commitlint --default-config
```

[標準の設定探索](https://commitlint.js.org/reference/configuration.html)で `commitlint.config.mjs`、`.commitlintrc`、`package.json` などの設定を利用できる。[`--default-config`](https://commitlint.js.org/reference/cli.html) はルールが見つからない場合に内蔵の `@commitlint/config-conventional` を使う。既存の設定が外部プリセットやプラグインを参照する場合は、その依存関係を用意する。設定や依存の読み込み失敗を既定値で隠さない。

PRの文字列は環境変数経由で引用して渡す。PR由来の設定ファイルはコードを実行できるため、読み取り権限に絞り、シークレットや書き込み権限を持つジョブから分離する。Draft状態や変更ファイルによるスキップを設けない。

## commitlintを必須チェックにする

必須化も依頼された場合は、対象ブランチのルールと実際に報告されるチェック名・提供元を照合する。

- キューを使わない場合は、PRで報告される `commitlint` を直接指定できる。
- [マージキュー](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/configuring-pull-request-merges/managing-a-merge-queue)では `merge_group: checks_requested` にも必須チェックの結果が要る。同梱例はPR専用。同じ名前の集約チェックを両方で報告し、PRでは最新のcommitlintと製品検証、キューではグループのhead SHAに対する製品検証と成果物検査の成功を確認する。

PRの文面だけを編集したときは、進行中の製品検証を取り消さないように `concurrency` の対象を分ける。検証結果を再利用できるのは対象のbase・head・テスト用マージSHAが一致する場合。マージ先の変更時は新しい組み合わせで検証する。

既存のチェックを置き換える場合は、必要なイベントで新しいチェックが動くことを確認してから切り替える。他の必須チェックを維持し、変更後の実効ルールを確認する。
