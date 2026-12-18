---
name: github-xp
description: GitHubでエクストリームプログラミング（XP）を実践するときに使う。Feature Issue・Task Issue（Sub-issue）での要求と作業の整理、GitHub Projectsでの作業選択、小さな変更のPR作成、オートマージとStacked PRを使った継続的統合、レビューとマージ後CIの監視、CI失敗時の復旧を扱う。
---

# GitHubで小さな変更を積み重ねる

## 依頼の範囲と完了条件

開発依頼の既定のゴールは、実装と検証を経てメインラインへ統合し、マージ後のCI成功まで確認すること。失敗した場合は[復旧後のCIと変更の有効性](references/integration-and-recovery.md#ci失敗時の復旧)を確かめる。依頼で範囲が絞られていれば、その境界を優先する。先行・後続のPRも、変更してよい範囲をPRごとに判断する。

| 依頼 | 完了条件 | 変更できる範囲 |
| --- | --- | --- |
| 要求整理のみ | 要求と受け入れ条件を示す | 依頼された記録だけ |
| PR作成まで | PRを作成し、URLを伝える | 対象の変更とPRの作成まで。オートマージの操作、キュー投入、マージは行わない |
| 監視のみ | 指定された状態を確認して報告する | 読み取りのみ。CI失敗時も修正、再実行、レビュー依頼、IssueやPRの更新は行わない |
| 統合まで | 各PRのマージ結果、マージ後CI、必要になった復旧の結果をリンク付きで報告する | 対象の変更、レビュー対応、統合、CIの復旧 |

## 機能開発とIssueの管理

機能開発では実装前に、誰がどの状況で何を達成したいか、必要な振る舞い、受け入れ条件をFeature Issueにまとめて合意する。既存の合意を活かし、IssueやProjectsの更新は依頼範囲に限る。

受け入れ条件には、何を観測すれば達成を判断できるかを示す。解釈が分かれる点は、操作と結果の具体例で確かめる。たとえば「取消しを通知する」なら、注文を取り消したときに送信要求を出せばよいのか、利用者にメールが届くことまで求めるのか。実装方法や検証ツールを指定するのは、要求や制約から必要な場合に限る。

- 次に試せる小さな成果と完了条件をTask Issueに書き、Featureの[Sub-issue](https://docs.github.com/en/issues/tracking-your-work-with-issues/using-issues/adding-sub-issues)として登録する。実装や検証で得た知見を要求と次のTaskに反映する。
- 独立した修正やリファクタリングには親Featureがなくてもよい。既存のIssueやPRを活かし、依頼範囲に合わせて追跡する。
- [Issueステータス](https://docs.github.com/en/issues/tracking-your-work-with-issues/learning-about-issues/about-issue-statuses)は自動更新を活かし、実際の進捗とずれたら更新する。一つのTaskが `In review` でも、実装が続くFeatureは `In progress` のままでよい。
- 複数の機能を見渡して作業を選ぶときは、既存のProjectsの[`Parent issue`](https://docs.github.com/en/issues/planning-and-tracking-with-projects/understanding-fields/about-parent-issue-and-sub-issue-progress-fields)でグループ化できる。[`Done` への移動にはIssueと同じ完了条件を適用する](#taskとfeatureの完了を判断する)。[ステータスの同期](https://docs.github.com/en/issues/tracking-your-work-with-issues/learning-about-issues/about-issue-statuses#syncing-statuses-with-projects)が有効なら、この操作でIssueも閉じる。

ペアプログラミングでは二人の人間がドライバーとナビゲーターを務め、プロンプトや重要な設計判断を相談し、AIを共同の開発ツールとして使う。XPとしてペアを推奨しつつ、個人で作業する場合はペアの参加を待たずに進めてよい。

## 小さなPRによる継続的統合

単独で統合できる小さな変更ごとにPRを分ける。原則として1 Taskにつき1 PRとし、必要に応じてさらに分ける。未完成の機能が利用者に影響する場合は、統合と公開を分けるか、変更の切り方を見直す。

レビューの深さは、誤った場合の影響と復旧の難しさに合わせる。たとえば料金計算なら合意した金額例、認可ならアクセスを拒むべき相手、データ移行なら欠損の検出と復旧方法が判断材料になる。

受け入れ条件の変更や残るリスクの受容は、人間が判断する。AIレビューや自動承認だけで了承を推定しない。既存の合意の範囲内なら確認を繰り返さず、判断と根拠は公開できる範囲でIssueやPRからたどれるようにする。

- 独立した変更は最新のメインラインから始める。未統合の変更に依存する場合は[Stacked PR](references/stacked-prs.md)で先行PRのブランチをベースにする。
- 作業中はDraft PRとして共有し、検証後に変更内容、判断理由、検証結果を本文に記録する。Task Issueはマージで自動的に閉じない `Refs #123` 形式で参照する。この参照だけではステータスは自動更新されない。[PRとIssueのリンク](https://docs.github.com/en/issues/tracking-your-work-with-issues/using-issues/linking-a-pull-request-to-an-issue)
- 統合まで担当するPRはレビューを依頼し、承認やCIの完了を待たずに[オートマージを予約する](references/integration-and-recovery.md#統合の予約と記録)。人間の判断が必要な場合は、その判断に先立って統合されないようにする。スタックでは最下段の未統合PRだけを対象にする。
- [レビューとCIの監視、統合、復旧](references/integration-and-recovery.md)は依頼範囲に従う。統合を進める間にCIが失敗したら開発と後続PRの統合を中断し、復旧を優先する。CIの成功を確認できない場合は理由と残る対応を報告する。

## TaskとFeatureの完了を判断する

ステータス同期の有無にかかわらず、次の条件をすべて満たしてから、依頼の範囲でIssueを閉じるかProjectsで `Done` に移す。

- 必要な変更がすべてメインラインに統合され、切り戻しなどで失われていない。
- 各PRのマージ後CIが成功している。別のコミットで障害を直した場合は、その復旧コミットのCI成功を確認する。マージ前のPRチェックで代用しない。
- Taskは個別の完了条件を、Featureは全体の受け入れ条件を満たしている。リリースが条件ならその結果も確認する。Sub-issueの進捗100%だけではFeatureの完了を判断しない。

利用者や依頼者が条件ごとに結果と根拠をたどれるようにし、未確認の範囲を伝える。既存のテスト名やCI結果で対応が分かれば、専用の対応表は要らない。不足があれば次のTaskを決める。
