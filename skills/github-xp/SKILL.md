---
name: github-xp
description: GitHubでエクストリームプログラミング（XP）を実践するときに使う。Issueでの要求整理、依存するPRの並行作業、レビュー・CI・マージの進捗管理を扱う。
---

# GitHubで小さな変更を積み重ねる

依頼から、利用者にとっての成果と、それを確かめる具体例を読み取る。目的が明確な修正はそのまま進める。仕様や依頼だけでは判断できず、解釈によって結果が変わる点は具体例で確かめる。

Issueの作成、PRの公開、レビュー依頼、マージは、依頼と対象リポジトリの運用に沿って行う。すでに合意した範囲の作業は、同じ確認を繰り返さずに進める。

## Issueで要求や進捗を共有する場合

既存のIssueやPRを活かす。大きな要求は、利用者が試せる振る舞いや、単独で検証できる成果を目安に分ける。小さな修正は、既存のIssueやPRだけで目的と結果を共有できる。

| 共有したいこと | GitHubでの扱い方 |
| --- | --- |
| 機能全体の目的と受け入れ条件 | Feature Issueに、誰がどの状況で何をできるか、操作と期待する結果を書く。 |
| 個別に追跡したい作業 | Task Issueに小さな成果と完了条件を書く。親があれば[Sub-issue](https://docs.github.com/en/issues/tracking-your-work-with-issues/using-issues/adding-sub-issues)で関連付けられる。 |
| 実装や検証で分かったこと | PRに変更内容、判断理由、検証結果を残す。要求が変わった箇所は元のIssueにも反映する。 |

[Issueステータス](https://docs.github.com/en/issues/tracking-your-work-with-issues/learning-about-issues/about-issue-statuses)は自動更新を活かす。例えば、個別のTaskが `In review` でも、ほかの実装が続くFeatureは `In progress` として扱える。複数の機能を見渡すには、Projectsの[`Parent issue`](https://docs.github.com/en/issues/planning-and-tracking-with-projects/understanding-fields/about-parent-issue-and-sub-issue-progress-fields)でグループ化すると残った作業が分かる。

完了の判断には、子Issueの件数よりも実際の受け入れ条件を使う。マージ後のCIやリリースまでが条件なら、PRでは `Refs #123` などで参照し、自動クローズを避ける。[ステータスの同期](https://docs.github.com/en/issues/tracking-your-work-with-issues/learning-about-issues/about-issue-statuses#syncing-statuses-with-projects)が有効な場合は、Projectの `Done` への移動でもIssueが閉じる点に注意する。

## PRでフィードバックを得る

変更のまとまりは、レビューして安全に統合できる範囲で決める。途中で設計やプレビューを共有するならDraft PRが役立つ。未完成の機能が利用者に影響する場合は、変更を小さく切るか、統合と公開を分ける。

レビューやCIの待ち時間には、並行して進められる作業を続ける。先行PRに指摘やチェック失敗があれば、現在の差分に関係するものから対応する。承認待ちの場合は、必要なレビューの依頼状況と対象のhead SHAを確認する。

## マージや監視を任された場合

監視だけの依頼では、PRやマージ設定を変更せずに状況を追う。

マージを任された場合は対象ブランチの保護ルールと許可された方式に従う。[オートマージ](https://docs.github.com/en/pull-requests/how-tos/merge-and-close-pull-requests/automatically-merging-a-pull-request)（`gh pr merge --auto`）を使うと、承認や必須チェックを待つ間に次の作業へ進める。すでにマージ可能なら即時に統合される場合があるため、対象PRと変更内容を先に確認する。

- 通常のPRでは [`gh pr merge`](https://cli.github.com/manual/gh_pr_merge) の `--match-head-commit` や[マージAPI](https://docs.github.com/en/rest/pulls/pulls#merge-a-pull-request)の `sha` で確認したheadを指定する。
- 最終PRタイトル・本文の原文保存が必要なら、直接マージでは `--subject` と `--body-file`、APIでは `commit_title` と `commit_message` を使える。待機中に原文が変わった場合は、予約したメッセージも合わせる。キューでは投入前に方式と既定メッセージを確認し、統合後に生成されたコミットと照合する。
- マージまで追跡する場合は、レビュー・必須チェックと実際のマージ結果を確認する。キューへの登録やオートマージの設定だけでは統合を確認できない。マージ後のCIも対象なら、統合されたコミットのSHAに対応する実行を完了まで追い、対象PRと結果を伝える。未マージで閉じられた場合や権限が足りない場合は、その理由を伝える。

## 依存する変更を並行して進める

先行PRに依存する差分だけを先にレビューしたいときは、[Stacked PR](https://docs.github.com/en/pull-requests/get-started/about-stacked-prs)を使える。例えば、予約一覧のPRをベースに予約番号で絞り込むPRを開くと、後者のレビューでは絞り込みの差分に集中できる。独立した変更は、通常の作業ブランチで進められる。

- 最下段のPRはメインラインを、後続PRは依存先のブランチをベースにする。GitHubの[スタック登録](https://docs.github.com/en/pull-requests/get-started/stacked-prs-quickstart)を使えない場合も、PR本文で依存関係を共有できる。
- [スタックのマージ](https://docs.github.com/en/pull-requests/how-tos/merge-and-close-pull-requests/merging-stacked-pull-requests)では対象に含まれるPRを確認する。GraphQLの [`includeStack: true`](https://docs.github.com/en/graphql/reference/pulls#enablepullrequestautomergeinput) は指定したPRより下の未統合PRも対象とする。1件ずつ統合するなら未統合の最下段を選ぶ。
- [非同期マージAPI](https://docs.github.com/en/rest/pulls/pulls#merge-a-pull-request-asynchronously)では、直接マージに `merge_action=direct_merge`、キュー投入に `merge_action=merge_queue` を使う。返されたUUIDで結果を取得し、`enqueued` ならその後のマージ状態を追う。
- 先行PRの変更や統合後は、後続PRのベース、差分、チェック、承認への影響を確認する。

## CIが失敗したとき

失敗した実行のSHAとログから、原因と影響範囲を切り分ける。問題のある変更に依存する統合は保留し、関係のない作業は続ける。PRの問題はそのPRで、メインラインの問題はリポジトリの復旧手順に沿って対処する。復旧は修正を含むコミットのCIで確かめる。
