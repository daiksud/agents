# 文書の読者と配置を決める

依頼や導入先の規約で決まっていない点は、同じ目的の既存文書に合わせる。例えば開発方針を `docs/engineering-policies/` で管理していれば、次の方針もそこに追加できる。

## 基本となる配置

短い説明なら既存ページの一節で足りる。別々に探したり更新したりする話題は分ける。以下は新たに配置を決めるときの例。

| 読者の目的 | 配置例 |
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

変更に着手する場所を見つけにくい場合は、親の案内やその場所の `README.md` から代表的な実装、テスト、詳しい手順へリンクすると役立つ。

GitHubでは [`.github/README.md` がルートのREADMEより優先される](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-readmes#about-readmes)。ルートの利用案内をトップに表示したい場合は、例えば `.github/CONTENTS.md` に開発者向けの案内を置ける。

## 機能仕様の対象と配置

開発者が実装や検証で参照する仕様には、観測できる振る舞いを具体例で示す。短い規則は既存の仕様に追記できる。機能ごとにシナリオを管理するなら、`docs/development/features/*.feature.md` に[Markdown with Gherkinで書く例](writing.md#利用者に提供する機能の振る舞いを書く)が参考になる。

公開APIやスキーマで定義済みの内容は、定義元を参照する。開発用スクリプトの使い方は、例えばそのスクリプトを使うセットアップやテストの手順で説明できる。

## 実行指示と保守資料を分ける

`AGENTS.md` や設定ファイルはツールが読み込む場所で管理する。スキルを単体で配布する場合は、実行に必要な手順や例を `references/`、テンプレートなどを `assets/` に同梱し、配布後も成立する相対リンクを使う。保守担当者だけが使う資料はリポジトリの開発者向け文書に置ける。

## 既存文書を移動・整理する

移動先に必要な内容、出典、ライセンス・帰属表示を引き継ぐ。対応中のバージョンの手順や移行ガイドなど、現在も必要な情報を保つ。本文のリンクに加え、frontmatter内のパス、目次、サイトのナビゲーションなどの参照元も更新する。
