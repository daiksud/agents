---
type: Instruction
title: リポジトリの設定ファイル
description: GitHub側の前提条件を確認し、依存関係の更新、PRのラベル付け、担当者、投稿用テンプレート、脆弱性の報告方法、任意の参加手順や問い合わせ先を整備する。
---

## 既存の設定を活かす

依頼に必要なファイルを導入先の言語や運用に合わせる。ファイルの追加と、それを使うGitHubの設定の有効化は別々に扱う。

Issueテンプレートを追加するときは、継承しているテンプレートを確認する。リポジトリ固有の有効なIssueテンプレート、または `.github/ISSUE_TEMPLATE/config.yml` を置くと、継承元のIssueテンプレートディレクトリ全体が使われなくなる。意図した投稿の選択肢を維持する。

## Dependabotのバージョン更新

Dependabotが対応する依存関係を持つリポジトリでは、デフォルトブランチの `.github/dependabot.yml` にバージョン更新を設定することを推奨する（SHOULD）。各エコシステムとディレクトリを実際のマニフェストに合わせる。変更を依頼されていない限り、既存のスケジュール、グループ化、無視する条件、レジストリの選択を維持する。現在対応しているエコシステムは[オプションのリファレンス](https://docs.github.com/en/code-security/reference/supply-chain-security/dependabot-options-reference)で確認する。

GitHub Actionsでは、ワークフローが `.github/workflows` にあっても、`package-ecosystem: github-actions` と `directory: /` を指定する。次の例はActionsだけを対象とする。週次のスケジュールは導入時の一例であり、既存の更新頻度を置き換えるものではない。

```yaml
version: 2
updates:
  - package-ecosystem: github-actions
    directory: /
    schedule:
      interval: weekly
```

バージョン更新の設定と、Dependabotアラートやセキュリティ更新の有効化は別の操作である。保存された設定と認識されたマニフェストを確認し、取得できる場合は更新ジョブの結果と作成されたPRも確認する。ファイルが存在することや、更新PRがないことだけでは、必要な依存関係が正しく対象になっているとは判断できない。

## PRの変更ファイルに応じたラベル付け

**MAY** 変更箇所をラベルで把握したいリポジトリでは、`actions/labeler` を使ってよい。採用する場合は、ルールを `.github/labeler.yml` にまとめ、イベントごとにLabelerを1回実行する構成を推奨する（SHOULD）。対象のラベルがすでに存在することを確認し、ラベル名とパスを導入先の運用に合わせる。

次の例は `changed-files` の `any-glob-to-any-file` で判定する。コードと文書が混在するPRにも `documentation` が付き、ワークフローも変わる場合は `github_actions` も付く。修正や機能追加の判断が必要な `bug` や `enhancement` は、PRの内容を確認して付ける。[Labelerのマッチ条件](https://github.com/actions/labeler/blob/v7.0.0/README.md#match-object)

```yaml
documentation:
  - changed-files:
      - any-glob-to-any-file: ['**/*.md', 'docs/**']
github_actions:
  - changed-files:
      - any-glob-to-any-file: ['.github/workflows/**', '.github/actions/**']
dependencies:
  - changed-files:
      - any-glob-to-any-file: [go.mod, go.sum, .github/workflows/actions.lock]
```

`sync-labels: true` では、差分に一致するパスがなくなると、設定に含まれるラベルは手動で付けたものも外れる。同期を有効にするなら、自動で付け外しするラベルだけを設定に含める。Dependabotの更新では、ワークフローや複合Actionの `uses:` だけが変わり、ロックファイルに差分が出ない場合がある。Dependabotが付けたラベルを保持するには、PR作成者に応じて `sync-labels` を切り替える方法がある。[Labelerの入力](https://github.com/actions/labeler/blob/v7.0.0/README.md#inputs) · [Dependabotのラベル設定](https://docs.github.com/en/code-security/reference/supply-chain-security/dependabot-options-reference#labels)

```yaml
sync-labels: ${{ github.event.pull_request.user.login != 'dependabot[bot]' }}
```

この設定では通常のPRで付け外しし、DependabotのPRでは一致するラベルを追加する。切り替えは実行全体に効くため、DependabotのPRでは後から一致するパスが消えても、`documentation` など付与済みのラベルが残る。

forkからのPRにもラベルを付ける場合は、対象リポジトリのActionsイベントポリシーが `pull_request_target` を許可するか確認する。公開リポジトリではGitHubの既定ポリシーが実行をブロックする場合がある。[GitHubの既定ポリシー](https://docs.github.com/en/actions/reference/security/securely-using-pull_request_target#default-policy-for-pull_request_target)

`pull_request_target` の `opened`、`synchronize`、`reopened` で実行し、LabelerにAPI経由でベースリポジトリのデフォルトブランチのルールを読ませる。PRのブランチをチェックアウトせず、PR側のコードも実行しない。既存ラベルを扱うジョブには既定の `GITHUB_TOKEN` を使い、`contents: read` と `pull-requests: write` を指定する。レビュー済みの公式リリースの完全なコミットSHAを固定し、[Actionsのロック](actions-lock.md)を確認する。[Labelerの推奨権限](https://github.com/actions/labeler/blob/v7.0.0/README.md#recommended-permissions) · [GitHubのイベント仕様](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#pull_request_target)

稼働確認には既存のPRと実行結果を活用する。例えば、複数ラベルの付与、差分が変わったときのラベル解除、Dependabotのラベル保持について、採用したルールと照合する。

## コードオーナー

保守の担当者を明示し、レビューを依頼するために、CODEOWNERSの利用を推奨する（SHOULD）。新しく配置する場合は `.github/CODEOWNERS` を優先し、有効な既存ファイルがある場合は尊重する。GitHubは `.github/`、リポジトリのルート、`docs/` の順に探し、最初に見つかったファイルを使う。PRではbase branchにあるファイルが使われる。

対象リポジトリへの明示的なwrite権限を持つ、実在するユーザーまたは表示可能なチームを指定する。次はCODEOWNERS自体も担当範囲に含める例で、`@OWNER` を実際の保守担当者に置き換える。

```text
* @OWNER
/.github/CODEOWNERS @OWNER
```

後に書かれた一致パターンが優先される。代表的なパスとCODEOWNERS自体に適用される担当者を確認し、GitHubが報告する構文エラーも確認する。担当者が存在しない、または権限が不足している場合は、担当者として割り当てられない。Draft PRでは、Ready for reviewにしたときにCode Ownerへレビューが自動で依頼される。

Code Ownerの承認をマージ条件にする場合は、承認できる担当者と機能の利用可否を確認してから、対応するRulesetまたはブランチ保護の条件を設定する。ファイルを置くだけでは承認は必須にならない。複数のCode Ownerがいる場合は、そのうち1人の承認で要件を満たせる。レビュアーを推測で補ったり、1人で管理するリポジトリに満たせない承認条件を課したりしない。

## IssueとPRのテンプレート

報告や提案にIssuesを使うリポジトリでは、簡潔なIssueテンプレートを用意することを推奨する（SHOULD）。PRを受け付けるリポジトリでは、簡潔なPRテンプレートを用意することを推奨する（SHOULD）。同等の既存テンプレートを維持し、不足している案内を補う場合にだけ、同梱のひな形を使う。

| 同梱ファイル | 導入先の配置場所 |
| --- | --- |
| [バグ報告](../assets/issue-templates/bug_report.yml) | `.github/ISSUE_TEMPLATE/bug_report.yml` |
| [機能提案](../assets/issue-templates/feature_request.yml) | `.github/ISSUE_TEMPLATE/feature_request.yml` |
| [テンプレート選択画面](../assets/issue-templates/config.yml) | `.github/ISSUE_TEMPLATE/config.yml` |
| [PRテンプレート](../assets/pull_request_template.md) | `.github/pull_request_template.md` |

テンプレートを表示するには、先にデフォルトブランチへマージする。Issue FormsはYAML形式で、PRには使えない。Issuesが無効な場合は、該当する依頼がない限り、テンプレートを配置するためだけにIssuesを有効にしない。

- 同梱のIssue Formsでは、問題または望む結果だけが必須。再現手順や環境などの入力欄は用途に応じて選ぶ。
- `blank_issues_enabled: true` なら空のIssueも作れる。`false` でもwrite以上の権限を持つ保守担当者向けの選択肢は残る。
- ラベル、担当者、プロジェクト、連絡先リンクは実在と用途を確認する。Issue Formsは存在しないラベルを作成しない。
- PR本文は見出しのない決定・概要で始め、背景、検討、影響、検証、参考を同じ見出しレベルで並べる。冒頭と実際の検証結果は残し、他の節は判断理由を失わない範囲で省略できる。PRの作成・更新前に、執筆用の案内を含むHTMLコメントを削除する。Devin Reviewがバッジの前後に追加する `devin-review-badge-begin` と `devin-review-badge-end` の対だけは残してよい。テンプレートは執筆を案内するものであり、レビュー、CI、本文が必要な内容を満たし続けることを強制しない。

構文やスキーマは静的に確認できる。表示を確かめる場合は、デフォルトブランチへの反映後に送信前の作成画面を使う。ダミーのIssueやPRを投稿する必要はない。

## 参加手順と問い合わせ先

**MAY:** 参加者に投稿や開発の進め方を案内したい場合、`.github/CONTRIBUTING.md` を用意してよい。Issue・PRの提出方法や必要な検証を、確認済みの運用に合わせて記載する。既存の文書にある手順はリンクで参照し、未確認のルールを作り上げない。[参加ガイドの公式仕様](https://docs.github.com/en/communities/setting-up-your-project-for-healthy-contributions/setting-guidelines-for-repository-contributors)では、IssueとPRの作成時に案内へのリンクが表示される。

**MAY:** 問い合わせ先や利用者向けの支援情報を案内したい場合、`.github/SUPPORT.md` を用意してよい。確認済みの窓口、対応範囲、FAQや既存文書へのリンクを記載する。担当者や応答期限を作り上げず、脆弱性の報告は既存のセキュリティポリシーに従って案内する。[サポート情報の公式仕様](https://docs.github.com/en/communities/setting-up-your-project-for-healthy-contributions/adding-support-resources-to-your-project)では、Issueの作成時に案内へのリンクが表示される。

ルートや `docs/` にある有効な既存ファイルや、継承している[既定のコミュニティ健全性ファイル](https://docs.github.com/en/communities/setting-up-your-project-for-healthy-contributions/creating-a-default-community-health-file)を活かす。

## セキュリティポリシー

保守しているプロジェクトでは、対応するバージョンまたはブランチと、実際に使える非公開の脆弱性報告先を示す `.github/SECURITY.md`、または同等の有効なセキュリティポリシーを用意することを推奨する（SHOULD）。保守担当者の対応範囲と、担当者が確認している報告先を確かめる。連絡先のメールアドレスや対応を約束する文言、脆弱性への対応手順を創作しない。

次のひな形は2か所のプレースホルダーを確認済みの情報に置き換えてから使う。

```markdown
# セキュリティポリシー

## 対応バージョン

<保守対象のバージョンまたはブランチ。>

## 脆弱性の報告

<確認済みの非公開報告先URL、または担当者が確認している連絡先。>
```

GitHubの非公開の脆弱性報告を使う場合は、報告先として案内する前に、利用可能で有効になっていることを確認する。Markdownファイルを置くだけでは、この機能は有効にならない。テスト用の脆弱性は送信せず、Securityページに表示される有効なポリシーと報告先を確認する。報告先が未定なら、使えないポリシーを公開せず、報告先を決める必要があることを伝える。
