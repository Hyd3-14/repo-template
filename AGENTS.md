# AGENTS

このリポジトリは Hyd3 repository の共通base templateです。生成先repoの目的に合わせて、不要な雛形は削除してください。

- 特別な指定がない限り、Issue、PR、commit本文、docsは日本語で書く。
- 秘密情報、個人情報、認証情報、session、履歴、cacheなどのruntime stateをcommitしない。
- 無関係な変更を混ぜず、所有者不明の既存変更を上書き・削除・stageしない。
- GitHub Actionsは各jobに必要最小限の`permissions`と`timeout-minutes`を明示し、外部Actionはfull SHA、checkoutでは`persist-credentials: false`を使う。
- GitHub contextの値をshellへ渡すときはstep-level `env:`を介し、shell内では環境変数をquoteする。静的なAction inputは`with:`に置く。
- repo固有のbuild、test、release手順は生成先repoのdocsへ追加する。
- Issue・PRを作成するときは`dotfiles`のグローバルCLI（`repo-issue` / `repo-pr`）で本文を組み立て、事前lintを通す（`## 変更点`のファイルツリーは`repo-pr tree`で生成する）。書式検査CIは`Hyd3-14/ci`の既定テンプレートフォールバックで行う。
- 公開OSSとして外部コントリビューターを受け入れる場合のみ、外部向けIssue/PRテンプレートを置き、`pr-writing-check.yml`に`only_actor: Hyd3-14`を設定する。
- 画面のスクリーンショットなどの視覚証跡はPR本文へ添付せず、グローバルCLIの`repo-pr-screenshots`でPull Request Artifacts（`gh pr-artifact publish`）へ集約する。
- PR作成時は、変更内容と関連Issueを確認して`review:*` labelを1つ付ける。迷う場合は上位の分類にし、変更ファイルの種類だけで`review: routine`へ下げない。基準は[`docs/operations/repo-baseline.md`の「レビュー要求label」](docs/operations/repo-baseline.md#レビュー要求label)を参照する。
- 開発toolとtaskはmiseで管理する。変更時は`mise run validate`を実行する。
- 領域別のSSoTマップを[`docs/README.md`](docs/README.md)に置く。着手前に該当するSSoTと突き合わせ、設計・仕様を変更するときはコードより先にSSoTを更新する。
- Issueは3層で遅延分解し、先送りのタスクを早すぎる段階から細分化しない。
