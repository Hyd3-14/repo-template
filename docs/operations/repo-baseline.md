# Repository Baseline

この文書は、`repo-template`から生成するHyd3 repositoryの共通前提を記録します。生成先repo固有の運用はここへ大量に戻さず、そのrepoのdocsへ追加してください。

<!-- START docs-toc -->

**目次**

- [責務](#%E8%B2%AC%E5%8B%99)
- [共通仕様](#%E5%85%B1%E9%80%9A%E4%BB%95%E6%A7%98)
- [GitHub Actions baseline](#github-actions-baseline)
- [Labels](#labels)
  - [レビュー要求label](#%E3%83%AC%E3%83%93%E3%83%A5%E3%83%BC%E8%A6%81%E6%B1%82label)
- [文書の目次](#%E6%96%87%E6%9B%B8%E3%81%AE%E7%9B%AE%E6%AC%A1)
- [CIの省略判定](#ci%E3%81%AE%E7%9C%81%E7%95%A5%E5%88%A4%E5%AE%9A)
- [Required files](#required-files)
- [検証](#%E6%A4%9C%E8%A8%BC)
- [mise task](#mise-task)
- [secret content scan](#secret-content-scan)
- [リポジトリ設定](#%E3%83%AA%E3%83%9D%E3%82%B8%E3%83%88%E3%83%AA%E8%A8%AD%E5%AE%9A)
- [Issue / PR ポリシー](#issue--pr-%E3%83%9D%E3%83%AA%E3%82%B7%E3%83%BC)
- [GitHub側で残る設定](#github%E5%81%B4%E3%81%A7%E6%AE%8B%E3%82%8B%E8%A8%AD%E5%AE%9A)

<!-- END docs-toc -->

## 責務

- `repo-template`: README、軽量AGENTS、labels、CI、依存更新など共通baseの元になるファイル一式を置く場所。
- `dotfiles`: `app`、`tooling`、`security`、`dotfiles-public-safe`などproject type固有overlayの管理元と、repo-preflight、repo-bootstrap、branch検査、publish workflow、drift検査、Issue/PR作成CLI（`repo-issue` / `repo-pr` / `repo-pr-screenshots`）など運用仕様と実行ロジックの管理元。overlayをrepo-templateに置かないのは、`Use this template`で作ったrepositoryに使わないoverlayまでコピーされるため。

## 共通仕様

- Issue titleには種別prefixを付けず、Issue Type（Feature、Bug、Chore、Documentation、Test、Security）で分類する。
- Issue間の依存の辺はGitHubのネイティブ依存（Relationships、またはghの`--blocked-by`／`--add-blocked-by`）だけが持ち、本文に辺を宣言しない。本文側の置き場はIssue Formsの「依存メモ」欄で、辺の理由と強さ（止まる依存か、検証・概算だけの依存か）だけを書く。辺と理由を分けるのは、本文の宣言が古くなってネイティブ側と食い違う事故を防ぐため。
- PR titleは原則Conventional Commits形式とする。
- PR本文は`ELI5（利用者への変化）`、`関連Issue`、`概要・設計判断`、`変更点`、`検証結果`、`補足・残リスク`の6見出しとする。レビュワーが、誰に何が変わるか、検証の十分性、取り消せるかと影響範囲をPR本文だけで判断できるようにするため。
- 画面のスクリーンショットなどの視覚証跡はPR本文へ添付せず、Pull Request Artifactsへ集約する。`dotfiles`のグローバルCLI（`repo-pr-screenshots`）がギャラリーを作り、`gh pr-artifact publish`で公開する（`gh extension install github/gh-pr-artifact`が必要。public previewのため利用権は利用者ごとに付与される）。`repo-pr-screenshots`は既定で変更前（`before`）と変更後（`after`）の両方の画像を必須検査し、新規画面など変更前が存在しない場合だけ`--new-ui`を明示指定して単一状態の公開を許可する。確認した画面幅もファイル名か`検証結果`に書く。スクリーンショットが撮れない環境では`検証結果`の未確認に理由を書き、撮れないこと自体はPRのブロッカーにしない。
- Issue・PRの作成は`dotfiles`のグローバルCLI（`repo-issue` / `repo-pr`）を使い、書式検査CIは `.github/workflows/pr-writing-check.yml` と `.github/workflows/issue-writing-check.yml` が `Hyd3-14/ci`（v1.7.0）の reusable workflow を呼ぶ薄い caller としてPR・Issueの作成・編集時に実行する（`rulesets/default-branch.json` の必須チェックに含まれないため集約jobは置かない）。Issueのlabel付与・解除では実行しない。リポジトリ内にIssue/PRテンプレートが無い場合は `Hyd3-14/ci` の既定テンプレートへフォールバックする。公開OSSとして外部コントリビューターを受け入れる場合のみ、外部向けテンプレートを配置し `pr-writing-check.yml` に `only_actor: Hyd3-14` を設定する。bot PR・Issue（`renovate[bot]`、`release-please[bot]`、`github-actions[bot]` など、loginが `[bot]` で終わるもの）とproduction宛PRはスキップする。
- branchは`<type>/<issue-number>-<short-summary>`とする。
- label nameは英語、descriptionは日本語とし、`area:`、`status:`、`review:`、`agent:`の4軸を使う。種別と優先度はlabelでは持たず、GitHubのIssue TypeとIssue Fieldsで持つ。
- `area:`は主な対象領域、`status:`は例外状態（相談待ち、ブロック中、レビュー待ち、保留）、`review:`はPRに必要な人間のレビュー行動、`agent:`はAgentへ委任した作業の処理状態を表す。
- 原則として`area:`は主対象を1つ付与する。横断Issueでは`area:`を複数付与してよい。`status:`は必要なIssueに最大1つ付与し、状態が解消したら外す。`review:`はPRに1つ付与する。
- 依存更新はRenovateが`renovate.json`で`Hyd3-14/ci`の共有プリセット（`github>Hyd3-14/ci`）を継承して行う。GitHub ActionsとDockerはminor/patch/digest、miseとnpmはminor/patchをweeklyでgroupingし、公開から7日間（`minimumReleaseAge`）待機する。PRには`area: dependency` labelを付け、majorは別PRで人間レビューとする。
- 依存更新のminor/patch/digestは、`Baseline static checks`、`GitHub Actions Static Checks`を含む全status checkが成功した場合だけRenovateが自動マージする。PRのdraft状態は手動保留の手段として維持する。

## GitHub Actions baseline

`pr-writing-check.yml`、`issue-writing-check.yml` は、Hyd3-14/ci の reusable workflow を呼ぶ薄い caller です。`github-actions-static-checks.yml` は、1つのjobから Hyd3-14/ci の composite action `actions/github-actions-static-checks` を直接呼びます。このactionは`arbitre`（ShellCheck連携。構文・型と、権限・timeoutなどのポリシーを`.github/arbitre.yaml`で検査）、`zizmor`、`pinact`の3つを直列に実行します。GitHub Actionsはjobごとに1分未満を切り上げて課金するため、jobを分けません。job名はそのまま required check 名になるので、ruleset が完全一致で参照する「GitHub Actions Static Checks」から変えないでください。

全workflowでは、次の規約を共通baselineとします。

- 各jobに必要最小限の`permissions`と合理的な`timeout-minutes`を明示する。
- 外部Actionとreusable workflowはfull 40-character commit SHAへ固定し、SHA横のversion annotationを維持する。
- `actions/checkout`では`persist-credentials: false`を指定する。
- secretをworkflow/job-level `env`へ広げず、必要なstepの`with`またはstep-level `env`へ限定する。
- GitHub contextの値をshellへ渡す場合はstep-level `env`を介し、shell内では環境変数をquoteする。静的なAction inputは`with`に置く。

依存更新はRenovateが`renovate.json`と`Hyd3-14/ci`の共有プリセットに従って行います。baselineにはDependabot設定や自動マージ用のworkflowを置きません。共有プリセットを更新する場合は`Hyd3-14/ci`へ、repo固有の追加ルールが必要な場合は`renovate.json`へ書きます。

## Labels

`.github/labels.yml`を宣言の基準にします。共通baselineは次の18 labelsです。

- `area: app`、`area: database`、`area: dependency`、`area: devex`、`area: ci`、`area: deployment`
- `status: needs-discussion`、`status: blocked`、`status: in-review`、`status: on-hold`
- `review: routine`、`review: human`、`review: decision`、`review: formal-verification`
- `agent: ready`、`agent: running`、`agent: blocked`、`agent: done`

`area:`は主対象の目安であり、repo固有の領域（特定のサブシステム等）は生成先で追加してよい。追加した`area:`のうち汎用性があるものは、templateへ還流する。

種別はIssue Typeで持ちます。共通の種別はFeature、Bug、Chore、Documentation、Test、Securityの6種で、Issue Formの`type:`キーが起票時に自動で設定します。優先度と期日はIssue Fieldsで持ちます（Priority、Start date、Target date）。旧`priority:` labelとの対応は、P0がUrgent、P1がHigh、P2がMediumです。Lowは優先度を付けないIssueの受け皿（いつかやる保管枠）とします。Issue Fieldsの値はIssue FormやURLからは設定できないため、Issueのサイドバー、Projects、API、GitHub Actionsのいずれかで設定します。TypeにpinしたFieldsだけがIssue画面へ自動表示されます。

既存labelを移行する場合は、共通scriptへrepo固有の対応表を埋め込まず、対象repoの実行時に`--rename OLD=NEW`を明示します。GitHub APIの改称を使うため、既存Issue/PRへの付与を保ったまま移行できます。削除を伴う場合は、先にdry-runで差分と利用状況を確認してください。

`status:`は例外状態の印としてだけ使います。通常の進捗（未着手、作業中、完了）はGitHub ProjectsのStatus（Todo、In Progress、Done）を基準とし、Projectの組み込み自動化で動かします。完了はGitHub IssueのOpen/Closedで判断し、`status: done`や`status: closed`は追加しません。

### レビュー要求label

`review:*` labelは、そのPRに対してレビュワーが次に取る行動を表します。Issue Typeや`area:*`が変更の種類・領域を表すのに対し、`review:*`は「人間が見る必要があるか」「人間の意思決定を待つ必要があるか」をPR一覧から判別するために使います。

PR作成者またはAI Agentは、PR作成時に変更内容と関連Issueを確認し、次のいずれか1つを付けます。

| label | 意味 | 代表例 |
| --- | --- | --- |
| `review: routine` | 通常のCI・レビュー手順で進められ、個別の人間判断を必須としない | 誤字修正、既存方針に沿ったpatch / minorの依存更新、挙動を変えないtestや文書の追加 |
| `review: human` | merge前に人間による内容確認が必要 | 画面や外部から見える挙動の変更、開発フロー・hook・CI・Agent向け指示の変更、DB migration、既存仕様に沿った認証・認可の変更 |
| `review: formal-verification` | 形式検証で担保できる変更で、人間のmerge前確認を必須としない | 形式検証の対象になっている不変条件・型・契約の変更で、検証が通っているもの |
| `review: decision` | 仕様・権限・運用・Production等の意思決定が確定するまでmergeしない | 未確定の仕様、権限や役割の新設・変更、データの保持・削除の決定、Production・deploy・secret運用の変更 |

分類では次を守ります。

- 1つのPRに`review:*`を複数付けない。複数に当てはまる場合は、より上位（`routine`／`formal-verification` < `human` < `decision`）の1つだけを付ける。
- `review:*`が付いていないPRを`review: routine`とみなさない。未設定は分類漏れとして扱い、気づいた人が分類する。
- 次の領域を含むPRは`review: routine`にしない。既存仕様の範囲内なら`review: human`以上、新しい判断を含むなら`review: decision`にする。
  - 認証・認可、権限・役割
  - DB schema、migration、seed
  - Production、deploy、secret、credentialの扱い
  - 主要な開発フロー（Git hook、CI、PR・レビュー手順、`AGENTS.md`、Agent向けSkill）、大きな依存・frameworkの変更
- 変更ファイルの種類だけで`review: routine`へ格下げしない。上位への引き上げは、作成者・レビュワー・AI Agentの誰でもいつでも行える。引き下げる場合は、理由をPRに記載する。

人間による確認や判断が必要なPRは、GitHubのPR一覧で次のように検索できます。

```text
is:pr is:open label:"review: human"
is:pr is:open label:"review: decision"
is:pr is:open -label:"review: routine" -label:"review: human" -label:"review: decision" -label:"review: formal-verification"
```

最後の検索は、分類漏れのPRを見つけるために使います。`review:*`はレビュー要求だけを表し、merge可能かどうかの判定、AIレビューの実行、GitHub ProjectsのStatusによる工程管理は担いません。

## 文書の目次

長いMarkdownには、見出しから生成した目次を置きます。`scripts/docs-toc-targets.json`へ対象文書を追加し、文書のタイトル見出しの後に次のmarkerを1組置いてから`./scripts/docs-toc`を実行します。

```markdown
<!-- START docs-toc -->
<!-- END docs-toc -->
```

- 目次には第2・第3階層の見出しを含めます。既存文書が第1階層で章を分けている場合は、対象に`"includeTopLevelSections": true`を指定します。
- anchorはGitHubの見出しIDと同じ規則で計算し、同名見出しの番号には目次に出さない見出しも数えます。コードブロック内の見出しは無視します。
- `./scripts/docs-toc --check`は書き換えずに更新漏れを検出し、Baseline CIで実行します。見出しを変えたら`./scripts/docs-toc`で再生成してください。
- 生成はPython標準libraryだけで行い、Node.jsなどの追加依存を要求しません。

## CIの省略判定

`scripts/ci-changes`は、PRの変更pathから重い検証jobを省略できるかを判定し、`run_heavy`を出力します。Baseline CIの`changes` jobが実行し、判定結果と理由をjob summaryに記録します。共通baseの`Baseline static checks`は軽いため、常に実行します。

- 省略を許可するのは、検証結果に影響しないと確認したpathだけです（README等の文書、`docs/**/*.md`、Issue Form、PR template、`.github/labels.yml`、`renovate.json`）。
- 許可一覧にないpath、renameの元path、PR以外のevent、SHAの不足、差分取得の失敗では、必ず`run_heavy=true`にします。
- 生成先repoでbuild、test、E2Eなどの重いjobを追加する場合は、`needs: changes`と`if: needs.changes.outputs.run_heavy == 'true'`を付けます。`if`で省略したjobはskippedとなり、required checkを満たします。
- 生成先repoで文書から検証対象を生成する場合など、文書変更が検証結果に影響するなら、許可一覧から外してください。

## Required files

- `README.md`
- `AGENTS.md`
- `CLAUDE.md`（`@AGENTS.md`だけを書く）
- `mise.toml`、`mise.lock`
- `SECURITY.md`
- `.editorconfig`
- `.gitattributes`
- `.gitignore`
- `.github/repo-baseline.yml`
- `.github/labels.yml`
- `renovate.json`
- `.github/workflows/ci.yml`
- `.github/workflows/github-actions-static-checks.yml`
- `.github/workflows/pr-writing-check.yml`
- `.github/workflows/issue-writing-check.yml`
- `scripts/ci-changes`
- `scripts/docs-toc`
- `scripts/docs-toc-targets.json`
- `scripts/check-baseline`
- `scripts/baseline-static-checks`

## 検証

```sh
mise install
mise run validate
zizmor --collect=all .
pinact run --check --verify-comment
```

`pinact`はversion annotationの検証時にGitHub APIを使うため、必要に応じてstep-levelの`GITHUB_TOKEN`またはローカルの認証済み環境を用意します。`mise run validate`はBaseline CIが呼ぶものと同じtaskで、必須file、空白、secretらしいfile名、workflowのpermissions、template契約、文書の目次、`scripts/tests`のunit test、arbitre、ShellCheck、gitleaksを実行します。zizmor、pinactは`GitHub Actions Static Checks` workflowで実行します。

## mise task

開発toolは`mise.toml`でversionを指定し、`mise.lock`でchecksumまで固定します。toolを追加・更新したら`mise lock`を実行し、`mise.lock`も一緒にcommitします。`minimum_release_age`により、公開から7日未満のreleaseは選びません。

task名は全repositoryで次の意味に揃えます。中身はrepositoryごとに違ってよいですが、同じ意味の作業には同じ名前を使います。

| task | 意味 | baseの状態 |
| --- | --- | --- |
| `validate` | mergeの前提になるhard gateをすべて実行する。Baseline CIはこのtaskだけを呼ぶ | 定義済み |
| `lint` | 変更しない静的検査 | 定義済み（arbitre、ShellCheck） |
| `fmt` | formatterなどでfileを書き換える | 定義済み（文書の目次を再生成） |
| `test` | 自動テストを実行する | 定義済み（`scripts/tests`のunit test） |
| `<対象>:check`、`<対象>:scan` | 特定の対象の検査 | `baseline:check`、`docs:check`、`secrets:scan`を定義済み |

repository固有の検査を足すときは、taskを追加して`validate`の`depends`へ加えます。CIへ直接stepを足さず、ローカルとCIで同じ検査を実行できる状態を保ちます。

## secret content scan

`secrets:scan`はgitleaksで、commit履歴、未stageの変更、stage済みの変更を検査します。未追跡のfileは検査しないため、commit前に`git add`してから`mise run validate`を実行すると確実です。CLIとして動かすため、GitHubのsecret scanningやgitleaks-actionのlicenseは不要です。

誤検知は、secretを削除・rotateできないことを確認したうえで、理由を書いて`.gitleaksignore`へfingerprintを追加します。

dotfiles側の`repo-preflight --agent`とcross-repo drift検査は、生成先repoへ必要な場合だけ適用します。

## リポジトリ設定

Pull Requestsのマージ方法やauto-mergeの可否などのリポジトリ設定は、`.github/repo-baseline.yml`の`repository_settings`を宣言の基準にします。共通baselineは次の値です。

- マージ方法はmerge commit、squash、rebaseのすべてを許可する
- `allow_auto_merge`はtrueとする。依存更新を自動マージできるよう、この設定を有効にしておく
- `allow_update_branch`はfalseとする
- `delete_branch_on_merge`はtrueとし、マージしたPRのブランチを自動で消す
- merge commitとsquashの既定メッセージは、タイトルをPRタイトル（`PR_TITLE`）、本文を空（`BLANK`）とする

適用は`scripts/apply-repo-settings`で行います。`--dry-run`で宣言と実物のズレを確認し、`--apply`でGitHub APIから流します。

```bash
python3 scripts/apply-repo-settings --repo OWNER/REPO --dry-run
python3 scripts/apply-repo-settings --repo OWNER/REPO --apply
```

生成先repoでは、リポジトリを作った直後と、宣言を変更したときに実行します。値の変更はtemplate側の`repository_settings`を正として還流します。

default branchのrulesetも宣言と適用に寄せます。宣言は`rulesets/default-branch.json`（PR必須・承認0件、必須チェックは`Baseline static checks`と`GitHub Actions Static Checks`、force pushと削除の禁止、required_linear_history）で、適用は`scripts/apply-rulesets`で行います。rulesetは個人アカウントのprivateリポジトリでも使えます。ただし必須チェックは、そのリポジトリで実際に走るcheckでなければマージを止めてしまうため、適用前にdry-runと合わせてcheckの有無を確認します。

```bash
python3 scripts/apply-rulesets --repo OWNER/REPO --dry-run
python3 scripts/apply-rulesets --repo OWNER/REPO --apply
```

対象リポジトリがbaselineのどこまで来ているかは、`scripts/check-baseline`でまとめて確認できます。labels、リポジトリ設定、rulesetの3領域について一致か差分かを表示し、差分があれば終了コード1を返します。rulesetの必須チェックに対応するworkflowが無い場合は、適用するとマージが止まる旨も警告します。

```bash
python3 scripts/check-baseline --repo OWNER/REPO
```

## Issue / PR ポリシー

Issue・PRの型、assignee、label、milestone、blocked依存の抜け漏れをCI枠を使わずに防ぐため、`.github/repo-baseline.yml` の `issue_policy` / `pr_policy` に作成時の検証ルールを宣言します。

- `default_language`: `ja`（個人リポジトリ既定）または `en`（公開OSSリポジトリ）。`template_set: auto` のとき、ローカルCLI（`repo-issue` / `repo-pr`）はこの値に応じて日本語・英語の共通テンプレートを自動選択します（リポジトリ直下に `.github/ISSUE_TEMPLATE/` や `.github/pull_request_template.md` がある場合はローカル側を優先します）。
- `issue_policy`: `default_assignee` / `require_assignee`、`require_labels`（既定は `area:` 1件以上）、`require_milestone`、`blocked_label`（`status: blocked`）と `require_blocked_by`（`status: blocked` 付与時に `--blocked-by` を必須化）を定義します。
- `pr_policy`: `default_assignee` / `require_assignee`、`require_labels`（既定は `review:` ちょうど1件）、`inherit_milestone_from_issue`（`--closes` 指定Issueからmilestoneを自動継承）、`require_milestone` を定義します。
- 個人Privateリポジトリでは `repo-issue` / `repo-pr` とローカル `gh` ガードで作成前に決定論的検証を完結させ、書式検査CIの実行枠消費を抑えます。外部コントリビューターを受け入れるPublic OSSリポジトリでは `default_language: en` に切り替え、必要に応じて無料枠の書式検査CIを併用します。

## GitHub側で残る設定

Dependabot alerts、secret scanning、private vulnerability reporting、secrets、GitHub App権限はファイルから自動適用しません。共通baseは追加のGitHub Code Security / Advanced Security機能を要求せず、Dependency Reviewなど利用条件のあるcheckは生成先repoでoptionalに追加します。`manual-tasks.md`に確認項目を残します。
