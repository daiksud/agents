---
type: Instruction
title: GitHubリポジトリの設定基準
description: リリース、PR、ブランチ保護、Actionsの設定を目的に応じて選び、既存の保護との整合を確認する。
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

依頼に関わる項目に[操作と判定](operations.md)を適用する。[セキュリティ機能](security.md)の有効化、[リポジトリファイル](repository-files.md)の追加、設定の強制は、それぞれ対象範囲を確認する。

## イミュータブルリリース

公開済みのタグやアセットの差し替えを防ぐには、`Settings` → `General` → `Releases` → `Enable release immutability` を使う。設定は今後のリリースに適用され、過去には遡及しない。

公開後にアセットを追加する運用なら、有効化の前に下書き段階ですべてのアセットを添付できるようにする。動作確認だけのために公開したり、タグやアセットを削除・再作成したりしない。

設定を戻しても、公開済みのイミュータブルリリースの制約は解除されない。タイトルと本文は引き続き編集できる。

## PRのマージ方式

許可する方式を変える場合は、`Settings` → `General` → `Pull Requests` または[リポジトリ更新API](https://docs.github.com/en/rest/repos/repos#update-a-repository)の `allow_squash_merge`、`allow_merge_commit`、`allow_rebase_merge` で対象の項目を更新する。

実効的なブランチルールやマージキューとの整合を確認する。例えば、直線的な履歴が必須のブランチではマージコミットを使えない。PRのメッセージを保存するだけなら、現在許可されている方式の設定を使う。

## PRとマージコミットのメッセージを揃える

メッセージ形式は、依頼された方式の既定値を `Pull request title and description` にする。`GET /repos/{owner}/{repo}` で現在値を取得し、`PATCH /repos/{owner}/{repo}` には次のうち対象の組だけを送って読み戻す。スカッシュ限定・直線履歴必須のリポジトリなら、スカッシュ用の2項目で本文保存を設定できる。取得できないフィールドは未確認とする。

| 対象の方式 | タイトル | 本文 |
| --- | --- | --- |
| スカッシュ | `squash_merge_commit_title=PR_TITLE` | `squash_merge_commit_message=PR_BODY` |
| マージコミット | `merge_commit_title=PR_TITLE` | `merge_commit_message=PR_BODY` |

原文保存を伴うマージを依頼された場合は、直前に最終タイトル・本文とhead SHAを取得する。APIを使う場合は次の経路に応じて記録を保存する。

- 通常の直接マージでは[マージAPI](https://docs.github.com/en/rest/pulls/pulls#merge-a-pull-request)に `commit_title`、`commit_message`、`sha` と許可された `merge_method`（`squash` または `merge`）を渡す。
- ネイティブのStacked PRは最下段の未統合PRから[非同期マージAPI](https://docs.github.com/en/rest/pulls/pulls#merge-a-pull-request-asynchronously)を使う。直接マージの場合は `merge_action=direct_merge` と通常の直接マージと同じ引数を渡し、UUIDが返ったら結果を取得する。
- キューでは投入前にキューの方式と既定メッセージを確認する。原文保存が必須で設定が対応しない場合は、投入を見合わせて差分を示す。非同期APIのキュー投入には `merge_action=merge_queue` と `sha` を指定する。`commit_title`・`commit_message`・`merge_method` は直接マージ専用である。

受付やキュー投入の後は、各PRのマージ状態を確認する。検証失敗などでキューから取り除かれた場合は理由を報告する。統合されたPRは対応するコミットSHAを特定し、実際に保存された件名・本文をPRの最終タイトル・本文と照合する。

## PRブランチの更新と削除

`Settings` → `General` → `Pull Requests` の `Always suggest updating pull request branches`（`allow_update_branch`）はbaseブランチの更新を案内する。ブランチの同期、テストの再実行、古いブランチのマージ防止は行わない。

マージ後の作業ブランチを自動削除するには `Automatically delete head branches`（`delete_branch_on_merge=true`）を使う。継続して使うブランチや既存の保護への影響を確かめる。

## PRの自動マージの許可

必須チェックと承認を満たしたPRのマージ待ちを減らしたい場合、`Allow auto-merge` を有効にしてよい。[公式ガイド](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/configuring-pull-request-merges/managing-auto-merge-for-pull-requests-in-your-repository)でプランと権限を確認し、既存の必須チェック、承認要件、許可されたマージ方式を維持する。

`Settings` → `General` → `Pull Requests`、または `GET /repos/{owner}/{repo}` の `allow_auto_merge` を確認する。承認済みなら、[リポジトリ更新API](https://docs.github.com/en/rest/repos/repos#update-a-repository)の `PATCH /repos/{owner}/{repo}` で `allow_auto_merge=true` だけを送信し、再取得する。これはリポジトリで自動マージを利用可能にする設定であり、個々のPRの自動マージ予約やマージ実行は含めない。

この設定はマージキューを必須とするブランチには適用されない。既存のキューを維持し、`allow_auto_merge` の値だけから、キュー経由での自動マージが使えるかどうかを判定しない。

## Rulesetによるブランチ保護

例えば統合ブランチでPRを必須にして削除とforce pushを防ぐ場合、次の手順で既存の保護と継承ルールを確認し、不足分だけを補う。

1. `GET /repos/{owner}/{repo}/branches/{branch}` または同等の手段でブランチの存在を確認する。想定と異なる名前のブランチや空のリポジトリに対し、暗黙に名前の変更、ブランチの作成、対象の変更を行わない。
2. `GET /repos/{owner}/{repo}/rulesets?includes_parents=true` の全ページと、対象、強制状態、包含・除外条件、ルールの定義元、バイパスの詳細を取得する。
3. `GET /repos/{owner}/{repo}/rules/branches/{branch}` の全ページを取得し、実際に有効なルールを照合する。このAPIは存在しないブランチにもルールを返すため、対象が存在する証拠にはならない。
4. `pull_request`、`deletion`、`non_fast_forward` と既存の追加ルールを確認する。evaluate／disabledの状態、対象の除外、不要なバイパスを見落とさない。バイパス情報を取得できないことは、例外がない証拠にはならない。
5. `Settings` → `Rulesets` または既存IDへの `PUT /repos/{owner}/{repo}/rulesets/{ruleset_id}` で、対象リポジトリが所有するRulesetの不足を補う。新規の `POST /repos/{owner}/{repo}/rulesets` は必要な場合だけ使う。対象範囲外の条件、ルール、パラメーター、例外は維持し、親のRulesetは変更しない。
6. 詳細と実効ルールを再取得する。初回の適用では従来のブランチ保護を削除せず、保護されない期間を作らない。検証のために、保護対象ブランチへ直接pushしたり、削除やforce pushを行ったりしない。

`required_approving_review_count` と `require_code_owner_review` を区別する。前者は全体の承認数、後者は対象パスのCode Ownerによるレビューの要件であり、複数の所有者がいる場合は一人の承認でよい。設定だけからPRが未承認と判断せず、PR作成者、適用されるCODEOWNERS、レビュー状態、マージ可否を照合する。

対象パスの唯一のCode OwnerがPR作成者の場合は自己承認できない。所有者以外の有効な承認が全体の必要承認数に算入される場合もあり、実効的な判定を確認する。Copilot Approvalsでも、`APPROVED` として算入される承認とコメントだけのレビューを区別する。人間によるレビューが明示されている場合はその要件に従う。

一人で管理するリポジトリに満たせない承認条件を追加しない。バイパスや例外の変更は、依頼範囲と影響を確かめる。

## 必須チェックと最新の変更への承認

チェックを必須にする前に、実在するチェック名、発行元App、対象イベント、成功した実行を確認する。CodeQLなどを有効化しても自動的に必須チェックにはならない。skipped／neutralでもステータスルールを満たせるため、意図した作業が実際に検証されるかを確認する。

最新のbaseとの組み合わせを検証する場合は、厳格モード（`strict_required_status_checks_policy=true`）やマージキューを検討する。厳格モードには少なくとも一つの必須チェックが必要で、キューでは `merge_group` にも必須チェックの結果が必要になる。

最新の変更への承認が必要な場合は、古い承認を取り消すか、レビュー可能な最新のpushへの承認を要求する。Code Ownerの要件は[対象のCODEOWNERS](repository-files.md)にも依存する。

## Actionsの依存関係ポリシー

`Settings` → `Actions` → `General` の `Require actions to be pinned to a full-length commit SHA` を使う場合、完全長SHAの直接指定と、有効な[ロックファイル](actions-lock.md)での固定が使える。ロック済みのActionのタグをSHAに書き換える必要はない。

`GET /repos/{owner}/{repo}/actions/permissions` の `sha_pinning_required` またはUIで現在値を確認する。強制する前に、使用中のブランチや呼び出すワークフローで固定漏れを解消する。外部の再利用可能なワークフローの呼び出しは強制やロックの対象外なので、必要な固定は参照元で完全長SHAを指定する。

強制するには、必須の `enabled` と既存の `allowed_actions` を維持して、`PUT /repos/{owner}/{repo}/actions/permissions` で `sha_pinning_required=true` を設定する。許可リストや上位ポリシーを緩めない。

ロックファイル自体を必須にする場合は、別の設定である `Settings` → `Actions` → `Policies` の `Require lockfile` を使う。Activeにする前に、呼び出される側やActionへの依存がないものを含む、対象の全ワークフローにロックファイルが導入されていることを確認する。

## ワークフローの既定の権限

`GITHUB_TOKEN` の既定権限を最小限にするには、`Settings` → `Actions` → `General` → `Workflow permissions` でリポジトリの内容とパッケージの読み取りを選ぶ。既定値を制限する前に、書き込みを必要とするワークフローやジョブの `permissions` で必要な権限を明示する。

`GET /repos/{owner}/{repo}/actions/permissions/workflow` で取得し、別項目の承認設定と無関係な挙動を維持したまま、対応する `PUT` で `default_workflow_permissions=read` を設定する。その後、結果を再取得する。リポジトリの既定値だけを根拠に、すべてのジョブが最小権限であると判断しない。
