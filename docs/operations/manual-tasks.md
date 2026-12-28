# 手動作業

repository fileだけでは完了しないGitHub側の設定を記録します。

## 初期設定

- [ ] default branchが`main`であることを確認する。
- [ ] Dependabot alertsとsecurity updatesを有効にする。
- [ ] 利用可能ならsecret scanningとprivate vulnerability reportingを有効にする。
- [ ] GitHub Actionsのdefault token permissionをread-onlyにする。
- [ ] `Baseline static checks`、`GitHub Actions Static Checks`の実際のcheck名を確認する。
- [ ] `scripts/apply-rulesets --repo OWNER/REPO --apply`でdefault branchのrulesetを適用する（宣言は`rulesets/default-branch.json`）。
- [ ] `GitHub Actions Static Checks`が Hyd3-14/ci の reusable workflow 経由で`jactionlint`成功後に`zizmor`、`pinact`を実行し、caller 側の集約jobが3結果を集約していることを確認する。
- [ ] Renovateの`renovate.json`が`Hyd3-14/ci`の共有プリセット（`github>Hyd3-14/ci`）を継承し、依存更新PRが作成されることを確認する。
- [ ] RenovateのGitHub Actions更新がfull SHAとversion annotationを維持したPRになることを確認する。

## Labels

`.github/labels.yml`を宣言の基準にします。labelの軸は`type`、`priority`、`area`、`status`、`review`です。`status`はIssueの現在状態を表し、必要なOpen Issueに最大1つ付与します。

通常の初期同期はcreate/updateだけにします。`Sync Labels` workflowはmainへの関連変更時に自動実行され、初回や任意の再同期は`workflow_dispatch`でも実行できます。

```sh
scripts/sync-labels --repo OWNER/REPO --dry-run
scripts/sync-labels --repo OWNER/REPO --apply
```

既存labelを新しい名前へ移行する場合は、対象のrename mappingを明示し、先にdry-runで`RENAME`、`CREATE`、`UPDATE`、`DELETE`の差分を確認します。`RENAME`はGitHub APIの改称を使うため、既存Issue/PRへの付与を保てます。

```sh
scripts/sync-labels --repo OWNER/REPO --dry-run --rename 'OLD LABEL=NEW LABEL' --prune
```

dry-runの出力と既存Issue/PRの付与状況を確認し、削除候補を残さないと判断できた場合だけ明示的に適用します。

```sh
scripts/sync-labels --repo OWNER/REPO --apply --rename 'OLD LABEL=NEW LABEL' --prune
```

`--rename`は対象repoごとに指定し、共通scriptへrepo固有のmappingを埋め込まないでください。通常のsyncでは`--prune`を使わず、不要labelの削除は移行判断と同時に行います。

## 生成先repoでの確認

- [ ] READMEとAGENTSを生成先repoの目的に合わせて更新する。
- [ ] Renovateの対象から外したいmanagerやpackage ruleがあれば`renovate.json`で無効にする。
- [ ] repo固有のlint、test、build、release手順を追加する。
- [ ] secrets、variables、environments、GitHub Appを必要な範囲だけ設定する。
- [ ] `mise run validate`、または必要に応じてdotfilesの`repo-preflight --agent`を実行する。
- [ ] Renovateのminor/patch/digest auto-mergeが全status check成功時だけ有効になり、major updateは手動レビューへ残ることを確認する。


## Optional security checks

Dependency Reviewは共通baseの必須workflowには含めません。public repository、またはprivate repositoryでGitHub Code Security / GitHub Advanced Security等の利用条件を満たす場合だけ、生成先repoで追加しrequired check化してください。
