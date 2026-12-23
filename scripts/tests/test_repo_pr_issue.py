from __future__ import annotations

import unittest
from pathlib import Path

from helpers import load_script

repo_pr = load_script("repo-pr")
repo_issue = load_script("repo-issue")
check_pr_body = load_script("check-pr-body")
check_issue_body = load_script("check-issue-body")

REPO_ROOT = Path(__file__).resolve().parents[2]
PR_TEMPLATE = (REPO_ROOT / ".github" / "pull_request_template.md").read_text(encoding="utf-8")
ISSUE_DIR = REPO_ROOT / ".github" / "ISSUE_TEMPLATE"


class DiffParsingTest(unittest.TestCase):
    def test_numstatとname_statusを融合する(self) -> None:
        numstat = repo_pr.parse_git_diff_numstat("10\t2\tscripts/repo-pr\n-\t-\timg/logo.png\n3\t0\told.txt\tnew.txt\n")
        # rename行はgitが {a => b} 形式で出すことがあるため通常行で確認する
        numstat2 = repo_pr.parse_git_diff_numstat("3\t0\tscripts/{old => new}.py\n")
        name_status = repo_pr.parse_git_diff_name_status("M\tscripts/repo-pr\nA\timg/logo.png\nR100\told.txt\tnew.txt\n")
        entries = repo_pr.merge_diff_entries(numstat, name_status)
        by_path = {entry["path"]: entry for entry in entries}
        self.assertEqual(by_path["scripts/repo-pr"]["additions"], 10)
        self.assertEqual(by_path["scripts/repo-pr"]["status"], "M")
        self.assertEqual(by_path["img/logo.png"]["status"], "A")
        self.assertIsNone(by_path["img/logo.png"]["additions"])
        self.assertEqual(by_path["new.txt"]["status"], "R")
        self.assertEqual(numstat2[0]["path"], "scripts/new.py")


class RenderDiffTreeTest(unittest.TestCase):
    def test_ツリー形式と符号と行数コメント(self) -> None:
        entries = [
            {"path": "scripts/repo-pr", "status": "A", "additions": 120, "deletions": 0, "summary": "PR作成支援を追加する"},
            {"path": "scripts/check-pr-body", "status": "M", "additions": 40, "deletions": 2, "summary": "検査を直す"},
            {"path": "docs/guide.md", "status": "D", "additions": 0, "deletions": 10, "summary": "古い手順を消す"},
            {"path": "README.md", "status": "M", "additions": 5, "deletions": 5, "summary": "説明を更新する"},
        ]
        text = repo_pr.render_diff_file_tree(entries)
        lines = text.splitlines()
        self.assertTrue(any(line.startswith("+") and "repo-pr" in line for line in lines), text)
        self.assertTrue(any(line.startswith(" ") and "check-pr-body" in line for line in lines), text)
        self.assertTrue(any(line.startswith("-") and "guide.md" in line for line in lines), text)
        self.assertTrue(any("├──" in line or "└──" in line for line in lines), text)
        self.assertIn("# +120 新規", text)
        self.assertIn("# +40 -2", text)
        self.assertIn("# -10 削除", text)
        self.assertTrue(all(line[:1] in "+- " for line in lines if line), text)

    def test_概要なしでも新規マーカーが付く(self) -> None:
        text = repo_pr.render_diff_file_tree([{"path": "a/b.py", "status": "A", "additions": 3, "deletions": 0}])
        self.assertIn("新規", text)


def valid_pr_spec() -> dict:
    return {
        "title": "feat(ci): 書式検査を追加する",
        "closes": [103],
        "eli5": {"targets": ["開発者"], "text": "書式逸脱をCIで検出できるようになる。"},
        "summary": "Python標準ライブラリで検査する。",
        "changes": ["検査スクリプトを追加する"],
        "entries": [
            {"path": "scripts/check-pr-body", "status": "A", "additions": 120, "deletions": 0, "summary": "書式検査を追加する"},
            {"path": "scripts/repo-pr", "status": "A", "additions": 80, "deletions": 0, "summary": "PR作成支援を追加する"},
        ],
        "verification": {
            "auto": ["mise run validate"],
            "manual": [],
            "unconfirmed": [],
            "criteria": [{"criterion": "無印diffを検出する", "result": "通過", "evidence": "unittest"}],
        },
        "screen": "なし",
        "supplement": {"revertable": "戻せる（revertで戻る）", "impact": "Issue・PR作成フロー"},
    }


class RenderBodyTest(unittest.TestCase):
    def test_repo_prの本文がcheck_pr_bodyを通過する(self) -> None:
        body = repo_pr.render_body(valid_pr_spec(), PR_TEMPLATE)
        self.assertIn("```diff", body)
        result = check_pr_body.check(body, PR_TEMPLATE)
        self.assertTrue(result["ok"], result["problems"])
        # 見出し順はテンプレート順（画面の変更が検証結果より前）
        self.assertLess(body.index("## 画面の変更"), body.index("## 検証結果"))

    def test_validate_specが不足を検出する(self) -> None:
        spec = valid_pr_spec()
        spec["eli5"] = {"targets": [], "text": ""}
        spec["verification"] = {"auto": [], "manual": []}
        errors = repo_pr.validate_spec(spec)
        self.assertGreaterEqual(len(errors), 3)


class RepoIssueTest(unittest.TestCase):
    def test_Formに沿って組み立てlintを通過する(self) -> None:
        form = repo_issue.load_form_for_type(ISSUE_DIR, "Feature")
        body = repo_issue.render_issue_body(form, {
            "背景": "書式逸脱がすり抜ける。",
            "提案": "linterで検出する。",
            "完了条件": "- [ ] 検出できる",
            "依存メモ": "なし",
        })
        self.assertIn("### 背景", body)
        forms = check_issue_body.load_forms(ISSUE_DIR)
        result = check_issue_body.check(body, forms, issue_type="Feature")
        self.assertTrue(result["ok"], result["problems"])

    def test_未知の種別はエラーになる(self) -> None:
        with self.assertRaises(ValueError):
            repo_issue.load_form_for_type(ISSUE_DIR, "Unknown")


if __name__ == "__main__":
    unittest.main()
