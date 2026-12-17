---
name: github-xp
description: GitHubでXPを実践するときに使う。機能要求とIssueの整理、小さな変更のPR作成、依存する変更の並行作業、レビューとCIの監視、マージ後の確認を扱う。
---

# GitHubで小さな変更を積み重ねる

依頼と対象リポジトリの運用から作業範囲を決める。統合まで任された変更は、実装、検証、PR作成、マージ、統合後のCI確認と報告までを一続きで進める。要求整理だけ、PR作成までなどの指定があれば、その範囲に従う。監視だけの依頼ではPRやマージ設定を変更しない。

## 機能開発とIssueの管理

機能開発では実装前に、誰がどの状況で何を達成したいか、必要な振る舞い、受け入れ条件をFeature Issueにまとめて合意する。既存の合意を活かし、判断が分かれる点は操作と観測できる結果を例にして確かめる。

- 次に試せる小さな成果と完了条件をTask Issueに書き、Featureの[Sub-issue](https://docs.github.com/en/issues/tracking-your-work-with-issues/using-issues/adding-sub-issues)として登録する。実装や検証で得た知見を要求と次のTaskに反映する。
- 独立した修正やリファクタリングには親Featureがなくてもよい。既存のIssueやPRを活かし、依頼範囲に合わせて追跡する。
- [Issueステータス](https://docs.github.com/en/issues/tracking-your-work-with-issues/learning-about-issues/about-issue-statuses)は自動更新を活かし、実際の進捗とずれたら更新する。一つのTaskが `In review` でも、実装が続くFeatureは `In progress` のままでよい。
- 複数の機能を見渡して作業を選ぶときは、既存のProjectsの[`Parent issue`](https://docs.github.com/en/issues/planning-and-tracking-with-projects/understanding-fields/about-parent-issue-and-sub-issue-progress-fields)でグループ化できる。[ステータスの同期](https://docs.github.com/en/issues/tracking-your-work-with-issues/learning-about-issues/about-issue-statuses#syncing-statuses-with-projects)が有効なら、`Done` への移動でもIssueが閉じるため、先に完了条件を確認する。

ペア開発では人間のドライバーとナビゲーターがプロンプトや重要な設計判断を相談し、AIを共同の開発ツールとして使う。個人作業はペアの参加を待たずに進める。

## 統合まで任された変更の進め方

対象リポジトリの権限、保護ルール、レビュー・マージ条件を守る。Task Issueがある場合は原則1 Taskにつき1 PRとし、必要に応じて単独で統合できる小さな変更に分ける。未完成の機能が利用者に影響する場合は、統合と公開を分けるか、変更の切り方を見直す。

1. 変更に着手したら、作業ブランチに最初のコミットをpushし、すぐにDraft PRを開く。対象のTask Issueがあれば本文から参照する。
2. 実装とローカルでの検証が済んだら、変更内容、判断理由、検証結果を本文に記録し、PRを `Ready for review` にしてレビューを依頼する。
3. レビューに出したら、必須チェックや承認の完了を待たず、対象PRのオートマージを有効にする。GitHub上で有効になったことを確認したら、依頼範囲内の次の変更にすぐ着手する。GitHubはマージ条件がそろった時点で統合する。[オートマージの手順](https://docs.github.com/en/pull-requests/how-tos/merge-and-close-pull-requests/automatically-merging-a-pull-request)
4. **マージまで監視する。** 後続の作業と並行して、GitHubで対象PRのレビュー、承認、CI、マージ状態を定期的に確認する。次の作業がない場合も監視を続ける。[先行PRに戻る条件](#先行prに戻る条件)に該当したら対応する。Draftへの差し戻しなどでオートマージが解除されたら、再びレビュー可能になった時点で最新の変更を確認して有効にし直す。
5. **マージ後のCIを確認し、結果を報告する。** GitHubでマージを確認したら、メインラインに統合されたコミットのSHAを特定し、そのSHAのCIを完了まで追う。失敗したら[CIの復旧手順](#ciが失敗したら復旧する)に従う。スタックでは1件ずつこの手順を繰り返す。最後に各PRのマージ結果と対応するCIの結果をリンク付きで伝える。未マージで閉じられた場合や、依頼者の対応が必要になった場合は、その時点で対象PRと理由を伝える。

通常のPRでは `gh pr merge --auto` に対象PRと許可された方式を指定する。最終PRタイトル・本文をコミットに保存する運用では、有効化時に原文を `--subject` と `--body-file`、対象のhead SHAを `--match-head-commit` で渡す。待機中にタイトルや本文を変更するときは、先にオートマージを解除し、更新した原文で有効にし直す。キュー経由ではキューの方式と既定メッセージが使われるため、投入前に原文保存の要件を満たすことを確認する。統合後はコミットの件名・本文をPRの原文と照合する。[GitHub CLIのマージオプション](https://cli.github.com/manual/gh_pr_merge)

有効化を試みた時点ですでにマージ可能なら、保護ルールに従ってそのまま統合する。通常のPRを[マージAPI](https://docs.github.com/en/rest/pulls/pulls#merge-a-pull-request)で直接統合する場合も、対象の `sha` と必要な原文を `commit_title`、`commit_message` に指定する。設定や権限によりオートマージを使えない場合は、PRのURLと理由を伝える。

Task Issueは、最後のPRのマージ後CIが成功し、Taskの完了条件を満たしたことを確認してから閉じる。マージ時に自動で閉じるリンクを避け、PR本文とコミットメッセージでは `Refs #123` で参照する。この参照だけではIssueのステータスは自動更新されないので、必要に応じて実際の進捗に合わせる。[PRとIssueのリンク](https://docs.github.com/en/issues/tracking-your-work-with-issues/using-issues/linking-a-pull-request-to-an-issue)

## Stacked PRで後続の変更を並行して進める

PR作成までを含む新しい依頼が未統合の先行PRに依存する場合は、先行PRの作業ブランチから分岐してすぐに着手する。最初のコミットをpushしたら、先行PRのブランチをベースに別のDraft PRを開く。先行PRのレビューやCIを待つ間も、新しい依頼の差分だけを実装・レビューできる。依存する変更がすでに統合されている場合や、独立した依頼では、最新のメインラインから分岐する。[Stacked PRの概要](https://docs.github.com/en/pull-requests/get-started/about-stacked-prs)

- 最下段のPRはメインラインをベースにする。後続PRの本文には、依存する先行PRを記し、対象のTask Issueがあれば参照する。
- GitHubのネイティブのStacked PRを利用できる場合は依存関係を登録する。以下のマージ操作は、統合を任されたPRだけで行う。先行PRのオートマージが登録を妨げる場合は、方式とコミットメッセージを控えて一時解除し、登録後に最下段のPRで復元する。登録できない場合もブランチの親子関係を保ち、解除した設定を元に戻す。[Stacked PRの作成手順](https://docs.github.com/en/pull-requests/get-started/stacked-prs-quickstart)
- オートマージの対象は最下段の未統合PRの1件とする。GraphQLでネイティブのスタックにオートマージを設定するには、そのPRを指定して `includeStack: true` を渡す。指定したPRより下の未統合PRも対象になるため、先行PRのマージ後のCIが成功したら、次の最下段のPRで有効にする。[オートマージの入力](https://docs.github.com/en/graphql/reference/pulls#enablepullrequestautomergeinput)・[Stacked PRのマージ仕様](https://docs.github.com/en/pull-requests/how-tos/merge-and-close-pull-requests/merging-stacked-pull-requests)
- スタックを[非同期マージAPI](https://docs.github.com/en/rest/pulls/pulls#merge-a-pull-request-asynchronously)で統合する場合、直接マージでは `merge_action=direct_merge` と通常の直接マージと同じ引数を渡す。UUIDが返ったら結果を取得する。キュー経由では最下段の1件に `merge_action=merge_queue` と `sha` を渡す。`enqueued` はキューへの登録完了を示す。対象PRのマージ後のCIが成功したら次のPRをキューに入れる。
- 先行PRの変更や統合後は、後続PRのベース、差分、CI、承認の状態を確認し、必要に応じて更新する。保護ルールを回避しない。

## 先行PRに戻る条件

後続の作業中は、統合を任された未マージの先行PRが次のいずれかに該当したときに、そのPRに戻る。

- **未対応のレビュー指摘がある。** 承認済みでも指摘を確認し、修正や回答を行う。
- **AIレビューが実行中でなく、かつPRが未承認である。** CopilotやCodexなどによる現在の変更のレビュー状況と、GitHub上の有効な承認を確認する。レビューが未依頼なら依頼し、すでに依頼済みなら進捗や承認待ちの理由を確認する。
- **現在の変更のCIが失敗している。** 承認やAIレビューの状態にかかわらず、失敗したチェックを調べて復旧する。

どの条件にも該当しなければ、後続の作業を続ける。

## CIが失敗したら復旧する

失敗した実行のSHAとログから、原因と影響範囲を切り分ける。統合を任された後続PRのうち、影響を受けるものは統合を止め、予約済みならオートマージを解除するかキューから外す。独立した作業は続ける。

PR上の問題はそのPRで直す。マージ後の失敗はメインラインの復旧を優先し、原因を修正するかリポジトリの手順に沿って変更を戻す。復旧したコミットのCI成功を確認し、影響を受けた後続PRのベース、差分、チェック、承認を見直して、解除したオートマージやキューへの登録を統合できる順に復元する。

## Featureの受け入れ条件を検証する

各Taskを統合した結果としてFeatureの受け入れ条件を満たすかを、利用者または依頼者が確認できる形で検証する。合意した条件ごとに実際の結果と未確認の範囲を伝え、不足があれば次のTaskを決める。

必要な変更がすべてメインラインに統合され、受け入れ条件を満たしたことを確認してFeature Issueをクローズする。Sub-issueの進捗が100%になったことだけを完了の根拠にしない。統合と機能のリリースは区別し、リリースが受け入れ条件に含まれる場合はその結果も確認する。
