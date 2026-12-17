---
name: continuous-delivery
description: GitHub ActionsのCI/CDを設計・改善するときに使う。PRやマージキューの検証、検証済み成果物の再利用、自動バージョン計算の組み込み、デプロイとリリースの分離を扱う。
---

# GitHub Actionsで継続的デリバリーを実践する

依頼と既存の運用に合わせて、どの変更を検証し、どの成果物をどこへ届けるかを決める。実行条件や権限が違う処理はジョブで分け、共通のステップにはComposite Action、ジョブ構成の共有には `workflow_call` が使える。

## デプロイとリリース

mainへの各pushで、更新後の先端SHA（`github.event.after`）を対象にデプロイする。サービスでは検証済みの成果物を本番環境へ展開する。任意の環境に全自動かボタン一つで展開できるようにする。CLIでは、そのSHAの検証済み成果物をGitHub ActionsのArtifactsに保存することをデプロイとする。

リリースは利用者に変更を公開する操作で、手動で開始し、以降の処理は自動化する。サービスではフィーチャーフラグなどで配備済み機能の公開を切り替えられる。バグ修正などはデプロイと同時に公開してもよい。CLIでは対象のmainのSHAに正式版のタグを付け、GitHub Releaseで公開する。

バージョン番号には[Semantic Versioning](https://semver.org/spec/v2.0.0.html)、コミットメッセージには[Conventional Commits](https://www.conventionalcommits.org/en/v1.0.0/)を強く推奨する。リリースでは採用した規則に従い、コミット履歴から次の[リリースバージョン](references/workflow-design.md#リリースバージョン)を自動計算してから公開する成果物を選ぶ。

## 構成例

| イベント | ワークフロー例 | 処理 |
| --- | --- | --- |
| `pull_request` | `pr.yml` | ビルド、lint、テストなどで変更を検証する（`screening`） |
| マージキューの `merge_group: checks_requested` | `merge-queue.yml` | グループのhead SHAで基本検証（`screening`）と候補成果物の検査（`inspection`）を行う |
| mainへの `push` | `push.yml` | 更新後の先端SHAに対応する検証済み成果物を再利用するか、生成・検査して配備する（`deployment`） |
| 手動起動の `workflow_dispatch` | `release.yml` | 配備済み機能を有効にする、または正式版を公開する（`release`） |

## 設計上の判断

- [ワークフロー設計](references/workflow-design.md)で、必須チェック、リリースバージョン、検証結果と配備・公開する成果物の対応を扱う。
- [安全性と設定](references/hardening.md)で、信頼できない入力やコードを扱うジョブと、認証情報や書き込み権限を持つジョブを分ける。
- [効率化](references/efficiency.md)で、キャッシュ、並列化、マトリクス、同時実行と取り消しの範囲を選ぶ。
- [ツールと実行環境](references/tooling.md)で、Actionsの依存更新、ランタイムとランナーの互換性を確認する。
