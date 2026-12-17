---
type: Guide
title: Conventional Commits
description: コミットの形式と変更の意味をそろえ、バージョン計算に必要な情報をマージ後も残す。
---

## 件名と本文

コミット件名は[Conventional Commits](https://www.conventionalcommits.org/en/v1.0.0/)の形式にする。PRタイトルをコミット件名に使う場合は、タイトルもこの形式に合わせる。

```text
<type>[optional scope][!]: <description>
```

- `type` は変更の目的で選ぶ。機能追加は `feat`、性能改善は `perf`、バグ修正は `fix` とする。ほかに `docs`、`refactor`、`test`、`ci` などを使う。
- `scope` は対象の領域やモジュールを示す。不要なら省く。
- `description` は実際の変更を簡潔に述べる。例は `fix(parser): reject empty input`。
- 本文を付けるなら変更内容と理由を記録する。件名・本文・フッターは空行で区切る。

互換性を保つ公開APIの非推奨化をminor更新に対応付けるには、`feat` で記録する方法がある。たとえば `feat(api): deprecate oldSearch in favor of search` はminor更新となる。後に `oldSearch` を削除する変更は、破壊的変更として記録する。

互換性を壊す変更は、任意のtypeに付けた `!`、または `BREAKING CHANGE: 説明`・`BREAKING-CHANGE: 説明` のフッターで示す。影響と必要な移行方法も説明する。

## マージ後に残す情報

履歴から採番する場合は、計算に使うメッセージに変更の種類や破壊的変更の情報を残す。スカッシュ時にPRタイトルだけが残る運用では、本文のフッターは失われるため、例えばタイトルに `!` を付ける。

自動検査を使う場合は、履歴に残るメッセージや対象リポジトリの規約に合わせて[検査対象を選ぶ](commitlint.md)。
