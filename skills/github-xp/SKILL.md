---
name: github-xp
description: GitHubでエクストリームプログラミング（XP）を実践するときに使う。Feature Issue・Task Issue（Sub-issue）での要求と作業の整理、GitHub Projectsでの作業選択、小さな変更のPR作成、オートマージとStacked PRを使った継続的統合、レビューとマージ後CIの監視、CI失敗時の復旧を扱う。
---

# GitHubで小さな変更を積み重ねる

依頼で明示的に範囲が絞られていない変更の既定のゴールは、実装と検証を経てメインラインに統合し、統合後のコミットでCIが成功することを確認してリンク付きで報告するまでとする。要求整理だけ、PR作成まで（オートマージやマージの前で停止）、監視だけ（PRやマージ設定を変更しない）など、範囲が指定された場合はその境界で止める。

## 機能開発とIssueの管理

機能開発では実装前に、誰がどの状況で何を達成したいか、必要な振る舞い、受け入れ条件をFeature Issueにまとめて合意する。既存の合意を活かし、判断が分かれる点は操作と観測できる結果を例にして確かめる。

- 次に試せる小さな成果と完了条件をTask Issueに書き、Featureの[Sub-issue](https://docs.github.com/en/issues/tracking-your-work-with-issues/using-issues/adding-sub-issues)として登録する。実装や検証で得た知見を要求と次のTaskに反映する。
- 独立した修正やリファクタリングには親Featureがなくてもよい。既存のIssueやPRを活かし、依頼範囲に合わせて追跡する。
- [Issueステータス](https://docs.github.com/en/issues/tracking-your-work-with-issues/learning-about-issues/about-issue-statuses)は自動更新を活かし、実際の進捗とずれたら更新する。一つのTaskが `In review` でも、実装が続くFeatureは `In progress` のままでよい。
- 複数の機能を見渡して作業を選ぶときは、既存のProjectsの[`Parent issue`](https://docs.github.com/en/issues/planning-and-tracking-with-projects/understanding-fields/about-parent-issue-and-sub-issue-progress-fields)でグループ化できる。[ステータスの同期](https://docs.github.com/en/issues/tracking-your-work-with-issues/learning-about-issues/about-issue-statuses#syncing-statuses-with-projects)が有効なら、`Done` への移動でもIssueが閉じるため、先に完了条件とマージ後CIの成功を確認する。

ペアプログラミングでは二人の人間がドライバーとナビゲーターを務め、プロンプトや重要な設計判断を相談し、AIを共同の開発ツールとして使う。XPとしてペアを推奨しつつ、個人で作業する場合はペアの参加を待たずに進めてよい。

## 小さなPRによる継続的統合

- **小さな変更単位:** 単独で統合できる小さな変更ごとにPRを分ける。Task Issueがある場合は原則1 Taskにつき1 PRとし、必要に応じてさらに小さく分ける。未完成の機能が利用者に影響する場合は、統合と公開を分けるか、変更の切り方を見直す。
- **PRの作成とレビュー準備:** 作業中はDraft PRとして共有し、検証が済んだら変更内容、判断理由、検証結果を本文に記録してレビューを依頼する。対象のTask Issueがあれば本文から参照する。
- **オートマージと監視のゴール:** 統合まで対象とするPRでは、保護ルール、権限、必須チェック、レビュー条件を守り、承認やCIの完了を待たずに[オートマージ](https://docs.github.com/en/pull-requests/how-tos/merge-and-close-pull-requests/automatically-merging-a-pull-request)を有効にして次の作業へ進む（すでにマージ条件を満たしていれば保護ルールに従って統合する）。オートマージを有効にできない場合はPRのURLと理由を伝える。統合までは後続の作業と並行して（次の作業がない場合も継続して）レビュー、承認、CI、マージ状態を監視し、[先行PRに戻る条件](#先行prに戻る条件)に該当したら対応する。Draftへの差し戻しなどでオートマージが解除された場合は、再びレビュー可能になった時点で有効にし直す。
- **マージ後のCI確認と報告:** マージを確認したらメインラインに統合されたコミットのSHAを特定し、そのSHAのCI完了まで追って、各PRのマージ結果とマージ後CIの結果をリンク付きで報告する。未マージで閉じられた場合や依頼者の対応が必要になった場合は、その時点で対象PRと理由を伝える。失敗時は[CIの復旧手順](#ciが失敗したら復旧する)に従う。
- **最終PRタイトル・本文とIssueの制約:** マージやオートマージの操作は確認済みのhead SHAに結び付ける。最終PRタイトル・本文をマージ時のコミットに保存する運用では、生成されたコミットの件名・本文が最終PRと一致するよう揃える。タイトルや本文の編集はhead SHAを変えないため、オートマージ待機中に編集する場合は編集前にオートマージを解除し、更新後にhead SHAを確認して新しい原文で有効にし直す（編集中に旧文面で統合されるのを防ぐため）。マージキュー経由ではキューのマージ方式と既定メッセージが要件を満たすことを投入前に確かめ、統合後に実際のコミットと照合する。Task Issueは最後のPRのマージ後CI成功と完了条件を確認してから閉じ、マージで自動クローズしない `Refs #123` 形式で参照する（`Refs` だけではステータスは自動更新されない）。[PRとIssueのリンク](https://docs.github.com/en/issues/tracking-your-work-with-issues/using-issues/linking-a-pull-request-to-an-issue)

## Stacked PRで後続の変更を並行して進める

PR作成までを含む新しい依頼が未統合の先行PRに依存する場合は、先行PRの作業ブランチから分岐し、先行PRのブランチをベースに後続PRを作成する。依存する変更がすでに統合されている場合や独立した依頼では、最新のメインラインから分岐する。[Stacked PRの概要](https://docs.github.com/en/pull-requests/get-started/about-stacked-prs)

- 最下段のPRはメインラインをベースにする。後続PRの本文には、依存する先行PRを記し、対象のTask Issueがあれば参照する。
- GitHubのネイティブのStacked PRを利用できる場合は依存関係を登録する。先行PRのオートマージが登録を妨げる場合は、方式とコミットメッセージを控えて一時解除し、登録後に最下段のPRで復元する。登録できない場合もブランチの親子関係を保ち、解除した設定を元に戻す。[Stacked PRの作成手順](https://docs.github.com/en/pull-requests/get-started/stacked-prs-quickstart)
- マージやオートマージの操作は、統合を範囲に含むPRだけに限定し、対象は最下段の未統合PRの1件とする。GraphQLでネイティブのスタックにオートマージを設定する場合、`includeStack: true` を指定すると対象より下の未統合PRも含まれるため、先行PRのマージ後CIが成功してから次の最下段のPRで有効にする。[オートマージの入力](https://docs.github.com/en/graphql/reference/pulls#enablepullrequestautomergeinput)・[Stacked PRのマージ仕様](https://docs.github.com/en/pull-requests/how-tos/merge-and-close-pull-requests/merging-stacked-pull-requests)
- [非同期マージAPI](https://docs.github.com/en/rest/pulls/pulls#merge-a-pull-request-asynchronously)で直接マージ（`merge_action=direct_merge`）する場合は受付時に返るUUIDで完了結果を取得し、キュー経由（`merge_action=merge_queue` と `sha`）では `enqueued` の登録完了後に先行PRのマージ後CI成功を確認してから次のPRをキューに入れる。
- 先行PRの変更や統合後は、後続PRのベース、差分、CI、承認の状態を確認し、必要に応じて更新する。保護ルールを回避しない。

## 先行PRに戻る条件

後続の作業中は、統合を範囲に含む未マージの先行PRが次のいずれかに該当したときに、そのPRに戻る。

- **未対応のレビュー指摘がある。** 承認済みでも指摘を確認し、修正や回答を行う。
- **AIレビューが実行中でなく、かつPRが未承認である。** CopilotやCodexなどによる現在の変更のレビュー状況と、GitHub上の有効な承認を確認する。レビューが未依頼なら依頼し、すでに依頼済みなら進捗や承認待ちの理由を確認する。
- **現在の変更のCIが失敗している。** 承認やAIレビューの状態にかかわらず、失敗したチェックを調べて復旧する。

どの条件にも該当しなければ、後続の作業を続ける。

## CIが失敗したら復旧する

PRのCIまたはマージ後のCIが失敗したら、進行中の開発と後続PRの統合を中断し、復旧を優先する。失敗した実行のSHAとログから原因と影響範囲を切り分け、統合を予約済みの後続PRがあればオートマージを解除するかキューから外す。

PR上の問題はそのPRで直す。マージ後の失敗はメインラインの復旧を優先し、原因を修正するかリポジトリの手順に沿って変更を戻す。復旧したコミットのCI成功を確認し、影響を受けた後続PRのベース、差分、チェック、承認を見直して、解除したオートマージやキューへの登録を統合できる順に復元してから開発を再開する。

## Featureの受け入れ条件を検証する

各Taskを統合した結果としてFeatureの受け入れ条件を満たすかを、利用者または依頼者が確認できる形で検証する。合意した条件ごとに実際の結果と未確認の範囲を伝え、不足があれば次のTaskを決める。

必要な変更がすべてメインラインに統合され、受け入れ条件を満たしたことを確認してFeature Issueをクローズする。Sub-issueの進捗が100%になったことだけを完了の根拠にしない。統合と機能のリリースは区別し、リリースが受け入れ条件に含まれる場合はその結果も確認する。
