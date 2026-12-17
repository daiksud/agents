---
name: versioning
description: コミット規約の整備、commitlintの導入、セマンティックバージョニングに基づく採番や自動計算の設計に使う。
---

# 変更内容とバージョンを対応付ける

既存のタグ、コミット規約、公開API、配布物を手掛かりに、依頼された部分を整える。コミット規約、形式検査、採番は個別に扱える。

| 目的 | 参照先 |
| --- | --- |
| 変更の種類や破壊的変更を履歴に残す | [Conventional Commits](references/conventional-commits.md) |
| コミットやPRの形式を検査する | [commitlintの導入](references/commitlint.md)、[PR用ワークフロー例](assets/commitlint.yml) |
| 互換性に基づいて次の番号を決める | [セマンティックバージョニングと計算例](references/semantic-versioning.md) |

履歴から自動計算する場合は、マージ後に残るメッセージを基準に、形式検査と採番で変更の種類や破壊的変更の解釈をそろえる。成果物に番号を埋め込むならビルド前に確定する。公開済みの版とタグの参照先は上書きしない。
