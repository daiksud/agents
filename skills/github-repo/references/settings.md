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

MUST／SHOULD／MAYの意味はスキル本体の定義に従う。[操作と判定](operations.md)に沿って、依頼の範囲を守る。

- **診断のみ** — 実効設定を読み取り、期待値との差と未確認の項目を報告する。[セキュリティ機能](security.md)も機能ごとに判定する。
- **承認済みの変更** — 依頼された差分だけを適用し、実効設定を再取得して照合する。強制ルールは、前提となる[リポジトリファイル](repository-files.md)や[Actionsのロック](actions-lock.md)が有効になってから適用する。

## イミュータブルリリース

**MUST:** 公開済みリリースのタグやアセットの差し替えを防ぐため、リリースのイミュータブル設定を有効にする。リリースがない場合も `Settings` → `General` → `Releases` → `Enable release immutability` を確認する。APIを使う場合は、公式の最新仕様で取得・更新への対応を確認し、エンドポイントやフィールドを作り上げない。

設定は今後のリリースに適用され、過去のリリースには遡及しないことを報告する。公開後のタグやアセットの更新を前提とする運用がないか調べる。

有効化を依頼された場合は、必要に応じて下書きにすべてのアセットを添付してから公開する運用に改め、設定を有効にして再表示する。設定を検証するためだけに公開しない。個々のリリースのイミュータブル表示は、承認済みの公開予定リリースに限って確認する。

タグやアセットを削除・再作成して移行しない。設定を戻すことと、公開済みのイミュータブルリリースの制約を解除することを混同しない。リリースのタイトルや本文が編集できないとは説明しない。

## PRのマージ方式

**SHOULD:** PRの判断記録を残すため、スカッシュマージとマージコミットを許可し、リベースマージを禁止する。既存のスカッシュ限定などの方針を尊重する。

| フィールド | 期待値 |
| --- | --- |
| `allow_squash_merge` | `true` |
| `allow_merge_commit` | `true` |
| `allow_rebase_merge` | `false` |

リポジトリ設定を実効的なブランチルールや使用中のマージキューと照合する。直線的な履歴を必須にするとマージコミットは使えない。取得できなかった値を既定値で補わない。

両方式の採用を依頼された場合は、`Settings` → `General` → `Pull Requests` または[リポジトリ更新API](https://docs.github.com/en/rest/repos/repos#update-a-repository)でマージ方式の差分を適用する。対象Rulesetでも両方式を使えるように関連設定を揃え、無関係な保護を維持する。

## PRとマージコミットのメッセージを揃える

対象の方式で既定値が `Pull request title and description` か、`GET /repos/{owner}/{repo}` で確認する。取得できないフィールドは未確認とする。

| 対象の方式 | タイトル | 本文 |
| --- | --- | --- |
| スカッシュ | `squash_merge_commit_title=PR_TITLE` | `squash_merge_commit_message=PR_BODY` |
| マージコミット | `merge_commit_title=PR_TITLE` | `merge_commit_message=PR_BODY` |

既定値の変更を依頼された場合は、`PATCH /repos/{owner}/{repo}` に対象の組だけを送る。スカッシュ限定・直線履歴必須のリポジトリなら、スカッシュ用の2項目で本文保存を設定できる。

最終タイトル・本文はそれだけで内容を理解できるようにし、レビュー済みの変更と揃える。本文からテンプレートの案内を含むHTMLコメントを削除する。Devin Reviewがバッジの前後に追加する一対のコメントだけは残してよい。合意した言語を守り、マージ時に翻訳や要約で記録を置き換えない。テンプレートや指示を編集する場合は既存ルールを確認し、同等の見出しを維持する。[承認済みのファイル変更](operations.md#承認済みのファイル変更)に従い、承認された差分だけを反映する。

PRの統合まで依頼された場合に限り、直前に最終タイトル・本文とhead SHAを取得し、経路に応じて記録を保存する。

- 通常の直接マージでは[マージAPI](https://docs.github.com/en/rest/pulls/pulls#merge-a-pull-request)に `commit_title`、`commit_message`、`sha` と許可された `merge_method`（`squash` または `merge`）を渡す。
- ネイティブのStacked PRは最下段の未統合PRから[非同期マージAPI](https://docs.github.com/en/rest/pulls/pulls#merge-a-pull-request-asynchronously)を使う。直接マージの場合は `merge_action=direct_merge` と通常の直接マージと同じ引数を渡し、UUIDが返ったら結果を取得する。
- キューでは投入前にキューの方式と既定メッセージを確認する。原文保存が必須で設定が対応しない場合は、投入を見合わせて差分を示す。非同期APIのキュー投入には `merge_action=merge_queue` と `sha` を指定する。`commit_title`・`commit_message`・`merge_method` は直接マージ専用である。

受付やキュー投入の後は、各PRのマージ状態を確認する。検証失敗などでキューから取り除かれた場合は理由を報告する。統合されたPRは対応するコミットSHAを特定し、実際に保存された件名・本文をPRの最終タイトル・本文と照合する。

## PRブランチの更新と削除

**SHOULD:** base branchの更新を見つけやすくするため、`Settings` → `General` → `Pull Requests` の `Always suggest updating pull request branches`（`allow_update_branch=true`）を推奨する。この案内はブランチを同期せず、テストを再実行せず、古いブランチのマージも防がない。これらの要件は後述の節で別途判定する。

**SHOULD:** マージ済みの作業ブランチを引き続き使う目的がなければ、`Automatically delete head branches`（`delete_branch_on_merge=true`）を推奨する。継続して使うブランチがある運用や、ブランチ保護を尊重する。

リポジトリAPIで両項目を確認できる。変更の対象は依頼された項目に限り、動作を示すためだけにテスト用ブランチをマージ・削除しない。

## PRの自動マージの許可

**MAY:** 必須チェックと承認を満たしたPRのマージ待ちを減らしたい場合、`Allow auto-merge` を有効にしてよい。[公式ガイド](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/configuring-pull-request-merges/managing-auto-merge-for-pull-requests-in-your-repository)でプランと権限を確認し、既存の必須チェック、承認要件、許可されたマージ方式を維持する。

`Settings` → `General` → `Pull Requests`、または `GET /repos/{owner}/{repo}` の `allow_auto_merge` を確認する。この設定はマージキューを必須とするブランチには適用されない。既存のキューを維持し、`allow_auto_merge` の値だけから、キュー経由での自動マージが使えるかどうかを判定しない。

有効化を依頼された場合は、[リポジトリ更新API](https://docs.github.com/en/rest/repos/repos#update-a-repository)の `PATCH /repos/{owner}/{repo}` で `allow_auto_merge=true` だけを送信する。個々のPRの自動マージ予約やマージ実行は含めない。

## Rulesetによるブランチ保護

**MUST:** 有効なRulesetで統合ブランチを保護し、PRを必須にして、削除とforce pushを防ぐ。統合先が指定されていればそのブランチを使い、指定がなければ確認済みのデフォルトブランチを使う。未対応のプランはアップグレードせず、利用不可として扱う。

### 読み取り専用の診断

| 対象 | 確認方法 | 判定の基準 |
| --- | --- | --- |
| 統合ブランチ | `GET /repos/{owner}/{repo}/branches/{branch}` または同等の手段 | 指定のブランチが存在する。実効ルールのAPIは存在しないブランチにもルールを返す |
| Rulesetの適用範囲 | `GET /repos/{owner}/{repo}/rulesets?includes_parents=true` の全ページと各Rulesetの詳細 | 定義元、対象、包含・除外条件、強制状態、バイパスを確認する。evaluate／disabledや対象外の設定は保護に数えない。バイパス情報を取得できなければ例外の有無は未確認とする |
| 実効ルール | `GET /repos/{owner}/{repo}/rules/branches/{branch}` の全ページ | `pull_request`、`deletion`、`non_fast_forward` と既存の追加ルールが有効である。継承したルールも含めて照合する |

`required_approving_review_count` と `require_code_owner_review` は別々に記録する。前者は全体の承認数、後者は対象パスのCode Ownerによるレビューの要件であり、複数の所有者がいる場合は一人の承認でよい。設定だけからPRが未承認と判断せず、PR作成者、適用されるCODEOWNERS、レビュー状態、マージ可否を照合する。

対象パスの唯一のCode OwnerがPR作成者の場合、自己承認ができないことを理由に、別の所有者や人間のレビュアーを作り上げない。所有者以外の有効な承認でもGitHubの実効的な必要承認数を満たせるため、承認状態とマージ可否を確認する。Copilot Approvalsが有効で、`APPROVED` として算入される承認は利用できる。既定のコメントだけのレビューは承認ではなく、人間によるレビューが明示的に求められている場合は、その要件も引き続き適用される。

### 承認済みのRuleset変更

対象リポジトリが所有するRulesetの不足だけを `Settings` → `Rulesets` または既存IDへの `PUT /repos/{owner}/{repo}/rulesets/{ruleset_id}` で補う。継承で満たせるルールは重複させず、新規の `POST /repos/{owner}/{repo}/rulesets` は必要な場合だけ使う。親のRulesetと対象範囲外の条件、ルール、パラメーター、例外を維持する。

- 空のリポジトリや想定外のブランチ名を理由に、ブランチの作成・改名や対象の変更を暗黙に行わない。
- 従来のブランチ保護、必須チェック、必要承認数、CODEOWNERSを維持し、保護されない期間を作らない。一人で管理するリポジトリで満たせない承認要件、署名、直線的な履歴を一律に追加しない。
- 不要なバイパスを追加せず、既存の例外を削除する前に影響と承認を確認する。適用後に詳細と実効ルールを再取得する。検証のための直接push、削除、force pushは行わない。

## 必須チェックと最新の変更への承認

**MUST、リポジトリがCIを使う場合:** 合意したチェックを、ブランチRulesetの必須ステータスチェックに設定する。CodeQLを有効にするだけでは必須にならない。実在するチェック名、想定する発行元App、対象のPRイベント、成功した実行を確認してから必須にする。適切なチェックがなければ前提条件として報告し、チェック名を作り上げない。skipped／neutralでもGitHubのステータスルールを満たせるため、既存チェックが意図した作業を実際に検証しているか確認する。

**MUST、必須チェックを使う場合:** マージ前にブランチが最新であることを要求する（`strict_required_status_checks_policy=true`）。または、現在のbaseとキュー内の変更を合わせて検証する既存のマージキューを維持する。厳格モードを機能させるには、少なくとも一つの必須チェックが設定されている必要がある。対応する `merge_group` のチェックがない状態でキューを有効にしない。ブランチ更新の案内を有効にするだけでは、このルールを満たさない。

**SHOULD、承認を必須にする場合:** 古い承認が新しい変更にも使われることを防ぐため、古くなった承認を取り消すか、レビュー可能な最新のpushへの承認を要求する。実際のレビュアーが満たせる方針を選び、より強い要件を維持したうえで、適用後の実効ルールを再取得する。Code Ownerの要件は[対象のCODEOWNERS](repository-files.md)にも依存する。

## Actionsの依存関係ポリシー

**MUST、Actionsを使う場合:** [Actionsのロック](actions-lock.md)に従って `gh actions-lock` を導入し、`Settings` → `Actions` → `General` にあるGitHubの標準機能 `Require actions to be pinned to a full-length commit SHA` を有効にする。有効なロックファイルはロック対象のActionについてこのポリシーを満たす。読みやすいタグ参照を、さらにSHAの直接指定へ書き換える必要はない。外部の再利用可能ワークフローを呼び出す参照はロックされないため、別途完全長SHAで固定する。

`GET /repos/{owner}/{repo}/actions/permissions` の `sha_pinning_required`、またはUIを確認する。前提となるファイルを導入先の手順で反映してから強制し、デフォルトブランチだけでなく、使用中のブランチや呼び出すワークフローも調べる。実行経路を確認できていない場合は、強制する準備ができていないものとして扱う。Actionsが無効であっても、断りなく有効にしてよい理由にはならない。

強制を依頼された場合は、変更直前に設定を取得し、必須の `enabled` と既存の `allowed_actions` を維持して、`PUT /repos/{owner}/{repo}/actions/permissions` で `sha_pinning_required=true` を設定する。許可リストや上位のポリシーを緩めない。適用後に設定とワークフローを再取得する。GitHub標準のSHA固定の強制は、再利用可能ワークフローの呼び出し参照を対象に含めず、ロックファイルが必要な依存関係を網羅している証拠にもならない。

**SHOULD、ロックファイル導入後:** `Settings` → `Actions` → `Policies` で、対象のワークフローに `Require lockfile` を有効にする。機能の利用可否と既存ポリシーの対象を確認する。ポリシーをActiveにする前に、対象の全ワークフローと、呼び出される側のワークフローへの導入を確認する。Actionへの依存がないワークフローにも導入が必要である。このポリシーとSHA固定の強制は別の設定である。ポリシーの対象範囲と強制状態を再取得し、影響する実行を確認する。失敗を隠すために、どちらかのポリシーを無効にしない。

## ワークフローの既定の権限

**MUST、Actionsを使う場合:** `Settings` → `Actions` → `General` → `Workflow permissions` を、リポジトリの内容とパッケージの読み取りに設定し、`GITHUB_TOKEN` の既定の権限を減らす。これは権限の上限ではなく既定値であり、ワークフローやジョブの `permissions` で追加の権限を付与できる。以前の既定値に依存するワークフローの権限を制限する前に、実際の必要性を調べ、必要な権限を明示する変更を済ませる。

`GET /repos/{owner}/{repo}/actions/permissions/workflow` で既定値を確認する。リポジトリの既定値だけを根拠に、すべてのジョブが最小権限であると判断しない。

変更を依頼された場合は、別項目の承認設定と無関係な挙動を維持したまま、対応する `PUT` で `default_workflow_permissions=read` を設定し、結果を再取得する。
