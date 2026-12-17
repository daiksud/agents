# 文書の読者と配置を決める

依頼や導入先の規約で決まっていない点は、同じ目的の既存文書に合わせる。例えば開発方針を `docs/engineering-policies/` で管理していれば、次の方針もそこに追加できる。

## 基本となる配置

規約や既存文書で決まらない場合は、以下を標準とする。利用者向けの文書は種類別に、開発者向けの仕様や手順は `docs/development/` にまとめる。機能仕様を除き、必要になった分類から単一ファイルで始める。別々に探したり更新したりする話題が増えたら、例えば `docs/guides.md` を `docs/guides/` 配下の文書に分ける。

| 読者の目的 | 標準の配置 |
| --- | --- |
| 目的、導入条件、利用開始の方法を知る | ルートの `README.md` |
| 概念や仕組みを理解する | `docs/concepts.md` |
| 学習環境で使い方を試す | `docs/tutorials.md` |
| 自分の環境で導入、運用、移行、トラブル対応を行う | `docs/guides.md` |
| API、CLI、設定の仕様を調べる | `docs/references.md` や生成されたリファレンス |
| 開発環境の準備や変更の出し方を知る | `CONTRIBUTING.md`、`docs/development/setup.md` |
| 内部構造や開発方針を知る | `docs/development/architecture.md`、`docs/development/policies.md` |
| テストや配布を行う | `docs/development/testing.md`、`docs/development/release.md` |

同じビルド手順でも、利用者がソースからインストールするためなら導入ガイド、開発者が配布物を作るためならリリース手順が探しやすい。両者が共有する仕様には同じ定義元を使う。

## ディレクトリ案内の配置

リポジトリ全体の構成案内を整備するときは、トップレベルの各ディレクトリに `README.md` を置く。下位では、実装パッケージ、ワークフロー、受け入れテストなど、開発者が変更に着手する場所を選ぶ。テストデータだけを置く小さなディレクトリは親の案内で説明する。既存のREADMEが同じ目的を果たす場合はそれを活かす。

各READMEには、その場所に何があり、どんな変更のときに見るのかを短く書く。代表的な実装やテスト、詳しい仕様・手順へ相対リンクを張る。`CONTRIBUTING.md` などの開発者向け索引からトップレベルの案内へ、親の案内から主要な下位の案内へたどれるようにする。Markdownやリンクの検査がある場合は、新しい案内も対象に含める。

GitHubでは `.github/README.md` がルートのREADMEより優先してリポジトリのトップに表示される。ルートの利用案内をトップに表示する場合は、`.github` の開発者向け案内だけを `.github/CONTENTS.md` とする。[GitHubのREADME表示順](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-readmes#about-readmes)

## 機能仕様の対象と配置

利用者に提供するCLIやAPI、サービスの機能仕様には、観測できる振る舞いを具体例で示す。置き場や形式を新たに決める場合は、最初の機能から1機能1ファイルで `docs/development/features/*.feature.md` に[Markdown with Gherkinで書く](writing.md#利用者に提供する機能の振る舞いを書く)。

公開APIやスキーマで定義済みの内容は、定義元を参照する。開発者だけが使うテスト補助やCI・保守用のスクリプトは機能仕様の対象外とし、必要に応じて開発手順で説明する。

## 実行指示と保守資料を分ける

`AGENTS.md` や設定ファイルはツールが読み込む場所で管理する。スキルを単体で配布する場合は、実行に必要な手順や例を `references/`、テンプレートなどを `assets/` に同梱し、配布後も成立する相対リンクを使う。保守担当者だけが使う資料はリポジトリの開発者向け文書に置ける。

## 既存文書を移動・整理する

移動先に必要な内容、出典、ライセンス・帰属表示を引き継ぐ。対応中のバージョンの手順や移行ガイドなど、現在も必要な情報を保つ。本文のリンクに加え、frontmatter内のパス、目次、サイトのナビゲーションなどの参照元も更新する。
