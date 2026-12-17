---
type: Instruction
title: GitHubリポジトリの設定基準
description: リリース、プルリクエスト、ブランチ保護、Actionsのポリシーについて、必須値、推奨値、任意の選択肢を定める。
---

## 目次

- [基準の適用](#基準の適用)
- [イミュータブルリリース](#イミュータブルリリース)
- [PRのマージ方式](#prのマージ方式)
- [PRとマージコミットのメッセージを揃える](#prとマージコミットのメッセージを揃える)
- [PRブランチの更新と削除](#prブランチの更新と削除)
- [PRの自動マージの許可](#prの自動マージの許可)
- [Rulesetによるブランチ保護](#rulesetによるブランチ保護)
- [必須チェックと最新の変更への承認](#必須チェックと最新の変更への承認)
- [Actionsの依存関係ポリシー](#actionsの依存関係ポリシー)
- [ワークフローの既定の権限](#ワークフローの既定の権限)

## 基準の適用

MUST／SHOULD／MAYの意味はスキル本体の定義に従う。期待値と実測値を区別し、変更操作は[操作と判定](operations.md)に従う。セキュリティ機能は[セキュリティ](security.md)に沿って個別に診断する。前提となる[リポジトリファイル](repository-files.md)や[Actionsのロック](actions-lock.md)を整備してから、それらに依存する強制ルールを有効にする。

## イミュータブルリリース

**MUST:** 公開済みリリースのタグやアセットの差し替えを防ぐため、リリースのイミュータブル設定を有効にする。リリースがない場合も設定を確認する。公式UIの `Settings` → `General` → `Releases` → `Enable release immutability` を確認し、承認済みであれば有効にして、再表示する。APIを使う場合は、公式の最新仕様で取得・更新への対応を確認し、エンドポイントやフィールドを作り上げない。

設定は今後のリリースに適用され、過去のリリースには遡及しないことを報告する。公開後のタグやアセットの更新を前提とする運用がないか調べる。必要なら、下書きの作成、すべてのアセットの添付、公開の順に進める手順へ先に変更する。設定を検証するためだけに公開しない。個々のリリースのイミュータブル表示は、承認済みの公開予定リリースに限って確認する。

タグやアセットを削除・再作成して移行しない。設定を戻すことと、公開済みのイミュータブルリリースの制約を解除することを混同しない。リリースのタイトルや本文が編集できないとは説明しない。

## PRのマージ方式

**SHOULD:** PRの判断記録を残すため、スカッシュマージとマージコミットを許可し、リベースマージを禁止する。既存のスカッシュ限定などの方針を尊重する。両方式の採用を依頼された場合は、`Settings` → `General` → `Pull Requests` または[リポジトリ更新API](https://docs.github.com/en/rest/repos/repos#update-a-repository)で、マージ方式の差分だけを適用する。

| フィールド | 期待値 |
| --- | --- |
| `allow_squash_merge` | `true` |
| `allow_merge_commit` | `true` |
| `allow_rebase_merge` | `false` |

リポジトリ設定を、実効的なブランチルールや使用中のマージキューと照合する。直線的な履歴を必須にするとマージコミットは使えないため、許可するマージ方式をリポジトリと対象Rulesetの間で揃える。両方式の採用を依頼された場合は、こうした関連設定の差分も含める。依頼された範囲だけを適用し、無関係な保護を維持したうえで、結果の設定を再取得する。取得できなかった値を既定値で補わない。

## PRとマージコミットのメッセージを揃える

メッセージ形式は、依頼された方式の既定値を `Pull request title and description` にする。`GET /repos/{owner}/{repo}` で現在値を取得し、`PATCH /repos/{owner}/{repo}` には次のうち対象の組だけを送って読み戻す。スカッシュ限定・直線履歴必須のリポジトリなら、スカッシュ用の2項目で本文保存を設定できる。取得できないフィールドは未確認とする。

| 対象の方式 | タイトル | 本文 |
| --- | --- | --- |
| スカッシュ | `squash_merge_commit_title=PR_TITLE` | `squash_merge_commit_message=PR_BODY` |
| マージコミット | `merge_commit_title=PR_TITLE` | `merge_commit_message=PR_BODY` |

最終タイトル・本文はそれだけで内容を理解できるようにし、レビュー済みの変更と揃える。本文からテンプレートの案内を含むHTMLコメントを削除する。Devin Reviewがバッジの前後に追加する一対のコメントだけは残してよい。合意した言語を守り、マージ時に翻訳や要約で記録を置き換えない。テンプレートや指示を編集する場合は既存ルールを確認し、同等の見出しを維持する。[承認済みのファイル変更](operations.md#承認済みのファイル変更)に従い、承認された差分だけを反映する。

実際にPRを統合するときは、直前に最終タイトル・本文とhead SHAを取得し、経路に応じて記録を保存する。

- 通常の直接マージでは[マージAPI](https://docs.github.com/en/rest/pulls/pulls#merge-a-pull-request)に `commit_title`、`commit_message`、`sha` と許可された `merge_method`（`squash` または `merge`）を渡す。
- ネイティブのStacked PRは最下段の未統合PRから[非同期マージAPI](https://docs.github.com/en/rest/pulls/pulls#merge-a-pull-request-asynchronously)を使う。直接マージの場合は `merge_action=direct_merge` と通常の直接マージと同じ引数を渡し、UUIDが返ったら結果を取得する。
- キューでは投入前にキューの方式と既定メッセージを確認する。原文保存が必須で設定が対応しない場合は、投入を見合わせて差分を示す。非同期APIのキュー投入には `merge_action=merge_queue` と `sha` を指定する。`commit_title`・`commit_message`・`merge_method` は直接マージ専用である。

受付やキュー投入の後は、各PRのマージ状態を確認する。検証失敗などでキューから取り除かれた場合は理由を報告する。統合されたPRは対応するコミットSHAを特定し、実際に保存された件名・本文をPRの最終タイトル・本文と照合する。

## PRブランチの更新と削除

**SHOULD:** base branchの更新を見つけやすくするため、`Settings` → `General` → `Pull Requests` の `Always suggest updating pull request branches` を有効にする。リポジトリAPIで `allow_update_branch` を取得・更新し、再取得する。この案内はブランチを同期せず、テストを再実行せず、古いブランチのマージも防がない。これらの要件は後述の節で別途判定する。

**SHOULD:** マージ済みの作業ブランチを引き続き使う目的がなければ、`Automatically delete head branches`（`delete_branch_on_merge=true`）を有効にする。継続して使うブランチがある運用や、ブランチ保護を尊重する。設定を再取得して確認し、動作を示すためだけにテスト用ブランチをマージ・削除しない。

## PRの自動マージの許可

**MAY:** 必須チェックと承認を満たしたPRのマージ待ちを減らしたい場合、`Allow auto-merge` を有効にしてよい。[公式ガイド](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/configuring-pull-request-merges/managing-auto-merge-for-pull-requests-in-your-repository)でプランと権限を確認し、既存の必須チェック、承認要件、許可されたマージ方式を維持する。

`Settings` → `General` → `Pull Requests`、または `GET /repos/{owner}/{repo}` の `allow_auto_merge` を確認する。承認済みなら、[リポジトリ更新API](https://docs.github.com/en/rest/repos/repos#update-a-repository)の `PATCH /repos/{owner}/{repo}` で `allow_auto_merge=true` だけを送信し、再取得する。これはリポジトリで自動マージを利用可能にする設定であり、個々のPRの自動マージ予約やマージ実行は含めない。

この設定はマージキューを必須とするブランチには適用されない。既存のキューを維持し、`allow_auto_merge` の値だけから、キュー経由での自動マージが使えるかどうかを判定しない。

## Rulesetによるブランチ保護

**MUST:** 有効なRulesetで統合ブランチを保護し、PRを必須にして、削除とforce pushを防ぐ。統合先が指定されていればそのブランチを使い、指定がなければ確認済みのデフォルトブランチを使う。継承したルールで基準を満たす場合は、リポジトリに重複するRulesetを作る必要はない。該当するRulesetを追加するときも従来のブランチ保護を維持する。未対応のプランはアップグレードせず、利用不可として扱う。

1. `GET /repos/{owner}/{repo}/branches/{branch}` または同等の手段でブランチの存在を確認する。想定と異なる名前のブランチや空のリポジトリに対し、暗黙に名前の変更、ブランチの作成、対象の変更を行わない。
2. `GET /repos/{owner}/{repo}/rulesets?includes_parents=true` の全ページと、対象、強制状態、包含・除外条件、ルールの定義元、バイパスの詳細を取得する。
3. `GET /repos/{owner}/{repo}/rules/branches/{branch}` の全ページを取得し、実際に有効なルールを照合する。このAPIは存在しないブランチにもルールを返すため、対象が存在する証拠にはならない。
4. `pull_request`、`deletion`、`non_fast_forward` と既存の追加ルールを確認する。evaluate／disabledの状態、対象の除外、不要なバイパスを見落とさない。バイパス情報を取得できないことは、例外がない証拠にはならない。
5. `Settings` → `Rulesets` または既存IDへの `PUT /repos/{owner}/{repo}/rulesets/{ruleset_id}` で、対象リポジトリが所有するRulesetの不足を補う。新規の `POST /repos/{owner}/{repo}/rulesets` は必要な場合だけ使う。対象範囲外の条件、ルール、パラメーター、例外は維持し、親のRulesetは変更しない。
6. 詳細と実効ルールを再取得する。初回の適用では従来のブランチ保護を削除せず、保護されない期間を作らない。検証のために、保護対象ブランチへ直接pushしたり、削除やforce pushを行ったりしない。

`required_approving_review_count` と `require_code_owner_review` は別々に記録する。前者は全体の承認数、後者は対象パスのCode Ownerによるレビューの要件であり、複数の所有者がいる場合は一人の承認でよい。設定だけからPRが未承認と判断せず、PR作成者、適用されるCODEOWNERS、レビュー状態、マージ可否を照合する。

対象パスの唯一のCode OwnerがPR作成者の場合、自己承認ができないことを理由に、別の所有者や人間のレビュアーを作り上げない。所有者以外の有効な承認でもGitHubの実効的な必要承認数を満たせるため、承認状態とマージ可否を確認する。Copilot Approvalsが有効で、`APPROVED` として算入される承認は利用できる。既定のコメントだけのレビューは承認ではなく、人間によるレビューが明示的に求められている場合は、その要件も引き続き適用される。

必須チェック、必要承認数、CODEOWNERSを維持する。新たなチェックは対象の方針、実在する名前、結果の発行元、対象イベント、成功履歴から選び、存在しないチェックを必須にしてマージを止めない。CodeQLの有効化は必須化を意味しない。一人で管理するリポジトリで満たせない承認要件、署名、直線的な履歴を一律に追加しない。不要なバイパスは追加せず、既存の例外を削除する前に影響と承認を確認する。未対応のプランは利用不可と記録し、有料プランへアップグレードしない。

## 必須チェックと最新の変更への承認

**MUST、リポジトリがCIを使う場合:** 合意したチェックを、ブランチRulesetの必須ステータスチェックに設定する。実在するチェック名、想定する発行元App、対象のPRイベント、成功した実行を確認してから必須にする。適切なチェックがなければ前提条件として報告し、チェック名を作り上げない。skipped／neutralでもGitHubのステータスルールを満たせるため、既存チェックが意図した作業を実際に検証しているか確認する。

**MUST、必須チェックを使う場合:** マージ前にブランチが最新であることを要求する（`strict_required_status_checks_policy=true`）。または、現在のbaseとキュー内の変更を合わせて検証する既存のマージキューを維持する。厳格モードを機能させるには、少なくとも一つの必須チェックが設定されている必要がある。対応する `merge_group` のチェックがない状態でキューを有効にしない。ブランチ更新の案内を有効にするだけでは、このルールを満たさない。

**SHOULD、承認を必須にする場合:** 古い承認が新しい変更にも使われることを防ぐため、古くなった承認を取り消すか、レビュー可能な最新のpushへの承認を要求する。実際のレビュアーが満たせる方針を選び、より強い要件を維持したうえで、適用後の実効ルールを再取得する。Code Ownerの要件は[対象のCODEOWNERS](repository-files.md)にも依存する。

## Actionsの依存関係ポリシー

**MUST、Actionsを使う場合:** [Actionsのロック](actions-lock.md)に従って `gh actions-lock` を導入し、`Settings` → `Actions` → `General` にあるGitHubの標準機能 `Require actions to be pinned to a full-length commit SHA` を有効にする。有効なロックファイルはロック対象のActionについてこのポリシーを満たす。読みやすいタグ参照を、さらにSHAの直接指定へ書き換える必要はない。外部の再利用可能ワークフローを呼び出す参照はロックされないため、別途完全長SHAで固定する。

`GET /repos/{owner}/{repo}/actions/permissions` の `sha_pinning_required`、またはUIを確認する。前提となるファイルを導入先の手順で反映してから強制し、デフォルトブランチだけでなく、使用中のブランチや呼び出すワークフローも調べる。実行経路を確認できていない場合は、強制する準備ができていないものとして扱う。Actionsが無効であっても、断りなく有効にしてよい理由にはならない。

変更直前に設定を取得し、必須の `enabled` と既存の `allowed_actions` を維持して、`PUT /repos/{owner}/{repo}/actions/permissions` で `sha_pinning_required=true` を設定する。許可リストや上位のポリシーを緩めない。適用後に設定とワークフローを再取得する。GitHub標準のSHA固定の強制は、再利用可能ワークフローの呼び出し参照を対象に含めず、ロックファイルが必要な依存関係を網羅している証拠にもならない。

**SHOULD、ロックファイル導入後:** `Settings` → `Actions` → `Policies` で、対象のワークフローに `Require lockfile` を有効にする。機能の利用可否と既存ポリシーの対象を確認する。ポリシーをActiveにする前に、対象の全ワークフローと、呼び出される側のワークフローへの導入を確認する。Actionへの依存がないワークフローにも導入が必要である。このポリシーとSHA固定の強制は別の設定である。ポリシーの対象範囲と強制状態を再取得し、影響する実行を確認する。失敗を隠すために、どちらかのポリシーを無効にしない。

## ワークフローの既定の権限

**MUST、Actionsを使う場合:** `Settings` → `Actions` → `General` → `Workflow permissions` を、リポジトリの内容とパッケージの読み取りに設定し、`GITHUB_TOKEN` の既定の権限を減らす。これは権限の上限ではなく既定値であり、ワークフローやジョブの `permissions` で追加の権限を付与できる。以前の既定値に依存するワークフローの権限を制限する前に、実際の必要性を調べ、必要な権限を明示する変更を済ませる。

`GET /repos/{owner}/{repo}/actions/permissions/workflow` で取得し、別項目の承認設定と無関係な挙動を維持したまま、対応する `PUT` で `default_workflow_permissions=read` を設定する。その後、結果を再取得する。リポジトリの既定値だけを根拠に、すべてのジョブが最小権限であると判断しない。
