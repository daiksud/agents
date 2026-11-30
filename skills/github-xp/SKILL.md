---
name: github-xp
description: >-
  GitHubを活用してエクストリームプログラミングを実践するときに使う。
  機能要求と受け入れ条件の合意、Feature Issueの作成・更新、
  Task Issueへの分割とSub-issueの登録、変更ごとのDraft PR作成、オートマージ有効化後の進捗監視と結果報告、
  IssueステータスやGitHub Projectsを使った作業の選択、Stacked PRの活用、CI失敗時の復旧をガイドする。
---

# GitHubでエクストリームプログラミングを実践する

利用者と要求を合意し、人間同士のペアで小さな変更を積み重ね、継続的にメインラインへ統合する。得られたフィードバックをもとに要求、計画、設計を見直す。IssueやPRの作成、タスクの消化、進捗の記録そのものを目的とせず、管理の手間によってフィードバックや統合を遅らせない。

## 作業の単位

| 成果物 | 記録する内容 |
| --- | --- |
| Feature Issue | 利用者が得たい価値、要求仕様、受け入れ条件 |
| Task Issue | 次の小さな成果と完了条件 |
| Pull Request（PR） | 実際の変更、判断理由、検証結果、対象のTask Issue |

IssueとPRは既存のものを確認し、重複して作らない。FeatureとTaskはIssueの役割を表す。リポジトリで対応するIssue typeを使える場合は利用し、使えない場合は既存の規約に従う。

変更を依頼されたら、実装、検証、PR作成、オートマージの有効化までを一続きの作業として進める。その後も対象PRを監視し、マージとCIの結果を依頼者に報告する。要求整理だけ、PR作成までなど、依頼者が範囲を指定した場合はそれに従う。対象リポジトリの保護ルール、権限、マージ条件を守る。

## Feature Issueで要求を合意する

利用者に提供する機能の要求をFeature IssueとしてGitHubにオープンし、対話を通じて以下を明確にする。

- 背景と目的: 誰がどんな状況で何を達成したいか。
- 要求仕様: 必要な振る舞い、業務ルール、制約。
- 受け入れ条件: 具体的な状況、操作、観察できる結果。

要求が大きければ、利用者が試せる小さなストーリーに分ける。実装方法や全Taskの詳細を事前に確定させる必要はない。要求仕様と受け入れ条件を利用者または依頼者と合意してから、その範囲の実装に着手する。新しい知見が得られたら対話し、Feature Issueを更新する。合意した要求を凍結しない。

## 次のTask Issueを決める

Featureの受け入れ条件と先行する変更の結果をもとに、次に達成する小さな成果を人間のペアで決める。そのTask IssueをFeature Issueの[Sub-issue](https://docs.github.com/en/issues/tracking-your-work-with-issues/using-issues/adding-sub-issues)として登録し、親子関係を確認する。登録できない場合は未登録であることと理由を伝える。

Taskは一つの目的と検証可能な完了条件を持ち、短時間で実装、検証、統合できる大きさにする。技術レイヤーごとの分割よりも、振る舞いや意味のある成果による分割を優先する。既存の振る舞いを保つリファクタリングも一つのTaskにできる。Featureと独立した不具合修正やリファクタリングには、形式のためだけにFeature Issueを作らず、Task Issueで扱ってよい。

## Issueステータスで進捗を共有する

候補は `Backlog`、次に取り組むと合意したら `Todo`、着手したら `In progress`、成果がレビュー段階に入ったら `In review` を目安にする。GitHubの自動更新を活かし、表示と実際の進捗がずれたときに更新する。Featureは機能全体の進捗を示す。一つのTaskがレビュー中でも、ほかの実装が続くFeatureは `In progress` のままでよい。[Issueステータスの仕様](https://docs.github.com/en/issues/tracking-your-work-with-issues/learning-about-issues/about-issue-statuses)

Issueを完了として閉じると `Done` が反映される。取りやめる場合は理由を残して `Not planned` を選び、重複の場合は元のIssueを指定して `Duplicate` を選ぶ。

## GitHub Projectsで次の作業を選ぶ

複数のFeatureやリポジトリを見渡して作業を選ぶときは、目的に合う既存のProjectに対象のIssueを追加する。要求や完了条件はIssueに記録し、ProjectのビューでそのIssueを並べる。共有したい一覧を既存のProjectで作れなければ、新設を提案する。単一リポジトリの進捗を見るには、Issuesのボードも使える。

- 次のTaskを選ぶときは、`Parent issue` でTaskをFeatureごとにまとめ、残っている受け入れ条件を確認する。[親Issueを使うビュー](https://docs.github.com/en/issues/planning-and-tracking-with-projects/understanding-fields/about-parent-issue-and-sub-issue-progress-fields)
- `Status` 別のボードで `In review` のTaskがたまっていたら、[先行PRに戻る条件](#先行prに戻る条件)に該当するPRを探す。

Projectとリポジトリの所有者が同じで、ステータスの同期が有効なら、Issueを完了として閉じるとProjectの同名の `Done` 列にも反映される。その列へ移す操作でもIssueが閉じる。移す前に、必要な変更のマージ後のCIが成功し、Taskの完了条件またはFeatureの受け入れ条件を満たしたことを確認する。[Projectとの同期](https://docs.github.com/en/issues/tracking-your-work-with-issues/learning-about-issues/about-issue-statuses#syncing-statuses-with-projects)

## 人間同士のペアで実装する

二人の人間がドライバーとナビゲーターを務め、AIへのプロンプト、次に試すテスト、重要な設計判断を対話して決める。AIは二人が共同で使う開発ツールとして、合意した範囲で作業し、結果と知見をペアに返す。AIをペアの代役にせず、事後のPRレビューでペアプログラミングを代替しない。TDDの一歩ごとにIssueやPRを作る必要はない。

## 一つの変更をDraft PRからマージ後のCIまで進める

単独で統合できる小さな変更一つにつき、PRを一つ作る。原則は一つのTask Issueにつき一つのPRとし、Taskを複数の変更に分けた場合は、それぞれで次のサイクルを回す。未完成の機能が利用者に影響する場合は、統合と公開を分けるか、変更の切り方を見直す。

1. 変更に着手したら、作業ブランチに最初のコミットをpushし、すぐにDraft PRを開く。本文に対象のTask Issueを記す。
2. 実装とローカルでの検証が済んだら、変更内容、判断理由、検証結果を本文に記録し、PRを `Ready for review` にしてレビューを依頼する。
3. レビューに出したら、必須チェックや承認の完了を待たず、対象PRのオートマージを有効にする。GitHub上で有効になったことを確認したら、依頼範囲内の次の変更にすぐ着手する。GitHubはマージ条件がそろった時点で統合する。[オートマージの手順](https://docs.github.com/en/pull-requests/how-tos/merge-and-close-pull-requests/automatically-merging-a-pull-request)
4. **マージまで監視する。** 後続の作業と並行して、GitHubで対象PRのレビュー、承認、CI、マージ状態を定期的に確認する。次の作業がない場合も監視を続ける。[先行PRに戻る条件](#先行prに戻る条件)に該当したら対応する。Draftへの差し戻しなどでオートマージが解除されたら、再びレビュー可能になった時点で最新の変更を確認して有効にし直す。
5. **マージ後のCIを確認し、結果を報告する。** GitHubでマージを確認したら、メインラインに統合されたコミットのSHAを特定し、そのSHAのCIを完了まで追う。失敗したら[CIの復旧手順](#ciが失敗したら復旧する)に従う。スタックでは1件ずつこの手順を繰り返す。最後に各PRのマージ結果と対応するCIの結果をリンク付きで伝える。未マージで閉じられた場合や、依頼者の対応が必要になった場合は、その時点で対象PRと理由を伝える。

通常のPRでは `gh pr merge --auto` に対象PRと許可された方式を指定する。最終PRタイトル・本文をコミットに保存する運用では、有効化時に原文を `--subject` と `--body-file`、対象のhead SHAを `--match-head-commit` で渡す。待機中にタイトルや本文を変更するときは、先にオートマージを解除し、更新した原文で有効にし直す。キュー経由ではキューの方式と既定メッセージが使われるため、投入前に原文保存の要件を満たすことを確認する。統合後はコミットの件名・本文をPRの原文と照合する。[GitHub CLIのマージオプション](https://cli.github.com/manual/gh_pr_merge)

有効化を試みた時点ですでにマージ可能なら、保護ルールに従ってそのまま統合する。通常のPRを[マージAPI](https://docs.github.com/en/rest/pulls/pulls#merge-a-pull-request)で直接統合する場合も、対象の `sha` と必要な原文を `commit_title`、`commit_message` に指定する。設定や権限によりオートマージを使えない場合は、PRのURLと理由を伝える。

Task Issueは、最後のPRのマージ後CIが成功し、Taskの完了条件を満たしたことを確認してから閉じる。マージ時に自動で閉じるリンクを避け、PR本文とコミットメッセージでは `Refs #123` で参照する。この参照だけではIssueのステータスは自動更新されないので、必要に応じて実際の進捗に合わせる。[PRとIssueのリンク](https://docs.github.com/en/issues/tracking-your-work-with-issues/using-issues/linking-a-pull-request-to-an-issue)

## Stacked PRで後続の変更を並行して進める

先行PRのマージ前に、その変更に依存する新しい依頼を受けたら、先行PRの作業ブランチから分岐してすぐに着手する。最初のコミットをpushしたら、先行PRのブランチをベースに別のDraft PRを開く。先行PRのレビューやCIを待つ間も、新しい依頼の差分だけを実装・レビューできる。依存する変更がすでに統合されている場合や、独立した依頼では、最新のメインラインから分岐する。[Stacked PRの概要](https://docs.github.com/en/pull-requests/get-started/about-stacked-prs)

- 最下段のPRはメインラインをベースにする。後続PRの本文には、依存する先行PRと対象のTask Issueを記す。
- GitHubのネイティブのStacked PRを利用できる場合は依存関係を登録する。先行PRのオートマージが登録を妨げる場合は、方式とコミットメッセージを控えて一時解除し、登録後に最下段のPRで復元する。登録できない場合もブランチの親子関係を保ち、解除した設定を元に戻す。[Stacked PRの作成手順](https://docs.github.com/en/pull-requests/get-started/stacked-prs-quickstart)
- オートマージの対象は最下段の未統合PRの1件とする。GraphQLでネイティブのスタックにオートマージを設定するには、そのPRを指定して `includeStack: true` を渡す。指定したPRより下の未統合PRも対象になるため、先行PRのマージ後のCIが成功したら、次の最下段のPRで有効にする。[オートマージの入力](https://docs.github.com/en/graphql/reference/pulls#enablepullrequestautomergeinput)・[Stacked PRのマージ仕様](https://docs.github.com/en/pull-requests/how-tos/merge-and-close-pull-requests/merging-stacked-pull-requests)
- スタックを[非同期マージAPI](https://docs.github.com/en/rest/pulls/pulls#merge-a-pull-request-asynchronously)で統合する場合、直接マージでは `merge_action=direct_merge` と通常の直接マージと同じ引数を渡す。UUIDが返ったら結果を取得する。キュー経由では最下段の1件に `merge_action=merge_queue` と `sha` を渡す。`enqueued` はキューへの登録完了を示す。対象PRのマージ後のCIが成功したら次のPRをキューに入れる。
- 先行PRの変更や統合後は、後続PRのベース、差分、CI、承認の状態を確認し、必要に応じて更新する。保護ルールを回避しない。

## 先行PRに戻る条件

後続の作業中は、未マージの先行PRが次のいずれかに該当したときに、そのPRに戻る。

- **未対応のレビュー指摘がある。** 承認済みでも指摘を確認し、修正や回答を行う。
- **AIレビューが実行中でなく、かつPRが未承認である。** CopilotやCodexなどによる現在の変更のレビュー状況と、GitHub上の有効な承認を確認する。レビューが未依頼なら依頼し、すでに依頼済みなら進捗や承認待ちの理由を確認する。
- **現在の変更のCIが失敗している。** 承認やAIレビューの状態にかかわらず、失敗したチェックを調べて復旧する。

どの条件にも該当しなければ、後続の作業を続ける。

## CIが失敗したら復旧する

PRのCIまたはマージ後のCIが失敗したら、進行中の開発と後続PRのマージを中断する。後続PRが自動で統合される状態なら、オートマージを解除するかキューから外す。PR上の失敗はそのPRで直す。マージ後の失敗はメインラインの復旧を優先し、原因を修正するか、リポジトリの手順に従って変更を戻す。復旧したコミットのCI成功を確認し、影響を受けた後続PRのベース、差分、チェック、承認を確認してから作業を再開する。中断時に解除したオートマージは、再び統合できる順に有効にする。

## Featureの受け入れ条件を検証する

各Taskを統合した結果としてFeatureの受け入れ条件を満たすかを、利用者または依頼者が確認できる形で検証する。合意した条件ごとに実際の結果と未確認の範囲を伝え、不足があれば次のTaskを決める。

必要な変更がすべてメインラインに統合され、受け入れ条件を満たしたことを確認してFeature Issueをクローズする。Sub-issueの進捗が100%になったことだけを完了の根拠にしない。統合と機能のリリースは区別し、リリースが受け入れ条件に含まれる場合はその結果も確認する。

## 進め方の例

窓口担当者が予約を確認できる機能をFeature Issueにし、予約一覧を表示できることと、予約番号で絞り込めることを受け入れ条件として合意する。

ペアは予約一覧のTaskをFeatureのSub-issueに登録し、最初のコミットで一覧表示のDraft PRを開く。実装とローカル検証を終えたらレビューを依頼し、オートマージを有効にする。一覧表示のPRのCIが実行中でも、予約番号で絞り込むTaskに着手する。一覧表示のブランチから分岐し、最初のコミットで絞り込みのDraft PRを開く。

一覧表示のPRに必要なチェックと承認がそろうと、GitHubがそのPRをマージする。マージ後のCIを待つ間は絞り込みのレビューを進める。ここで一覧表示のCIが失敗したら絞り込みの作業を中断する。メインラインを修正してCI成功を確認し、絞り込みの差分とチェック、承認を確認して再開する。

一覧表示のサイクルが完了したら、絞り込みのPRでオートマージを有効にする。マージ後はそのコミットのCI成功を確認する。各Taskは完了条件を満たした時点で閉じ、最後に窓口担当者の操作で両方の受け入れ条件を確かめてFeatureを完了する。
