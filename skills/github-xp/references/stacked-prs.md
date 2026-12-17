# 依存する変更をStacked PRで進める

[Stacked PR](https://docs.github.com/en/pull-requests/get-started/about-stacked-prs)の最下段はメインラインをベースにする。後続の変更は未統合の先行PRのブランチから分岐し、そのブランチをベースにPRを作る。本文に先行PRと該当するTask Issueを記す。すでに依存先が統合されていれば、最新のメインラインから分岐する。

## 依存関係の登録

利用できる場合は[GitHubのネイティブのスタック](https://docs.github.com/en/pull-requests/get-started/stacked-prs-quickstart)に依存関係を登録する。登録できなくてもブランチの親子関係は保つ。

先行PRのオートマージが登録を妨げる場合は、依頼範囲に応じて扱う。

- 後続PRの作成だけを依頼された場合や、先行PRの統合が対象外の場合は、先行PRの設定を維持し、登録できなかった理由を伝える。
- 両方の統合を担当し、先行PRが最下段の未統合PRなら、方式とコミットメッセージを控えて一時解除できる。登録の成否を問わず、対象とhead SHAを確認し、解除した予約を同じPRで復元する。条件が変わり復元できない場合は理由を伝える。

## 統合の順序

統合を担当する最下段の未統合PRを1件ずつ扱う。各PRの[統合の条件](integration-and-recovery.md#統合の予約と記録)は予約を復元するときにも適用する。[オートマージの入力](https://docs.github.com/en/graphql/reference/pulls#enablepullrequestautomergeinput)で `includeStack: true` を指定すると、対象より下の未統合PRも含まれる。[スタックのマージ仕様](https://docs.github.com/en/pull-requests/how-tos/merge-and-close-pull-requests/merging-stacked-pull-requests)

[非同期マージAPI](https://docs.github.com/en/rest/pulls/pulls#merge-a-pull-request-asynchronously)で直接マージする場合（`merge_action=direct_merge`）は受付時に返るUUIDで完了結果を取得する。キュー経由（`merge_action=merge_queue` と `sha`）の `enqueued` は登録完了を示す。

先行PRの変更や統合後は、後続PRのベース、差分、CI、承認を確認し、依頼の範囲で更新する。保護ルールを守り、先行PRの実際のマージと[マージ後CIの成功](integration-and-recovery.md#マージ後のciを確認する)を確認してから、次のPRのオートマージ、キュー投入、マージに進む。失敗時は[復旧後の再開条件](integration-and-recovery.md#ci失敗時の復旧)に従い、修正コミットのCIが成功して依存先の変更が揃えば次に進める。
