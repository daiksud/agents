---
type: Instruction
title: 無料のセキュリティ機能を診断して有効にする
description: 対象リポジトリに適用できる無料機能を洗い出し、前提条件と費用を確認してから有効にする。
---

## 機能ごとの無料範囲を確認する

依頼に関わる機能の利用条件を現在の公式仕様と対象リポジトリで確かめる。公開範囲や所有者、プラン、言語、上位のポリシーによって利用可否や費用が変わる。`advanced_security` の一括有効化で個別設定を代用しない。

[操作と判定](operations.md)に沿って、既定で利用できる機能、設定変更や前提条件の整備が必要な機能を区別する。以下は候補で、変更方法は有効化も依頼された場合に使う。

| 確認対象 | 取得・適用・再確認 |
| --- | --- |
| 依存関係グラフ（Dependency graph） | セキュリティ設定・グラフ、状態、対応マニフェストを確認する。設定できる場合は有効化し、再確認する。依存関係が0件であることと無効であることは区別する |
| Dependabot alerts | `GET /repos/{owner}/{repo}/vulnerability-alerts` またはUIで確認し、同じエンドポイントへ `PUT` する。対象の存在と権限を確認してからHTTP応答を解釈し、再取得する |
| Dependabot security updates | `GET /repos/{owner}/{repo}/automated-security-fixes` の `enabled`、`paused`、依存関係を確認し、同じエンドポイントへ `PUT` する。有効でも一時停止中なら実行可能とは判定せず、原因と残作業を示す |
| Secret scanning／リポジトリ単位のpush protection | `security_and_analysis.secret_scanning`、`secret_scanning_push_protection` またはUIで確認する。無料の条件とsecret scanningの前提条件を確認し、`PATCH /repos/{owner}/{repo}` で必要なフィールドだけを有効にして、再取得する |
| Code scanning／CodeQL | `GET /repos/{owner}/{repo}/code-scanning/default-setup`、ワークフロー、解析結果から、構成と言語を確認する。既定のセットアップが適する場合だけ、同じエンドポイントへの `PATCH` で `state=configured` を設定するか、UIを使う。設定と実際の解析結果を確認する |
| Copilot Autofix／AI code detection | 利用可否、設定、既存スキャンへの依存を確認する。ライセンスやスキャン結果だけを根拠に、有効と判断しない |
| 依存関係レビュー（Dependency review） | 利用可否とPRの依存関係の差分を確認する。切り替えスイッチがない場合は、機能が提供されていることを記録する。dependency-review-actionでマージを止める仕組みは、別のワークフロー・ポリシー整備として扱う |
| 追加のsecret scanning機能 | non-provider patterns、validity checks、AI secret detection、custom patterns、delegated bypassなどについて、UIと公式の対応状況を確認する。外部への情報送信や例外の扱いを確認する |
| その他の無料機能 | private vulnerability reporting、dependency submission、artifact attestationsなどを、公式の対応状況と対象リポジトリでの利用可否に照らして確認する。リポジトリ設定、既定の提供機能、ファイル変更、アカウント・Organization単位の機能を区別する |

## 有効化の前提条件と順序

- 無料のライセンスと、Actions・ランナー・ストレージの実行費用を区別する。課金や試用を開始せず、追加費用が不明な操作は保留する。無料範囲外であることだけを理由に、既存の有料機能を無効にしない。
- 依存関係グラフやスキャンなど、対象機能の前提を先に整える。セキュリティ更新のPRのマージ、アラートの却下、スキャンの必須化は個別に扱う。
- CodeQLの高度なセットアップを活かす。対象言語やビルドに応じた[ワークフローの変更](operations.md#承認済みのファイル変更)が必要なら、それを反映してから依存する設定を適用する。設定済み、解析成功、アラート0件は区別する。
- アカウント単位のpush protectionだけでは、リポジトリの設定を確認したことにならない。上位のポリシーや外部への情報送信が判断に影響する場合は、対象の機能と影響を示す。
- Dependabotのセキュリティ更新はバージョン更新の設定なしでも有効にできる。バージョン更新の設定やSECURITY.mdは[リポジトリファイル](repository-files.md)を参照する。

## 完了の確認

機能ごとに、取得した設定、必要な解析・ワークフローの結果、既定で提供される機能の根拠を示す。読み取り専用の診断では、追加のスキャン、テスト用シークレットのpush、模擬的な脆弱性の追加は行わない。既存のアラートから、設定の失敗や取得不可を推測しない。

`security_and_analysis` の取得には適切な権限が必要であり、フィールドがないことやnullは、無効である証拠にはならない。アラート本文、シークレットの値、非公開の依存関係を公開Issueやログへコピーしない。必要な対象、機能名、状態、アクセス権で保護された参照先だけを記録する。
