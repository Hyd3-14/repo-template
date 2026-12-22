from __future__ import annotations

import unittest
from pathlib import Path

from helpers import load_script

check_pr_template = load_script("check-pr-template")

TEMPLATE = Path(__file__).resolve().parent.parent.parent.joinpath(
    ".github", "pull_request_template.md"
).read_text(encoding="utf-8")

FULL_BODY = "\n".join(
    line for line in TEMPLATE.splitlines() if line.startswith("## ")
) + "\n"


class CheckPrTemplateTest(unittest.TestCase):
    def test_テンプレの見出しが揃った本文は通る(self) -> None:
        result = check_pr_template.check_pr_template(
            body=FULL_BODY,
            title="feat(ci): PRテンプレ検査を追加する",
            template_text=TEMPLATE,
        )
        self.assertTrue(result["ok"])
        self.assertEqual(result["missing_headings"], [])

    def test_見出しが欠けた本文は不足を列挙する(self) -> None:
        body = FULL_BODY.replace("## 検証結果\n", "")
        result = check_pr_template.check_pr_template(
            body=body, title="feat(ci): PRテンプレ検査を追加する", template_text=TEMPLATE
        )
        self.assertFalse(result["ok"])
        self.assertEqual(result["missing_headings"], ["## 検証結果"])

    def test_コードフェンス内の見出しは数えない(self) -> None:
        body = "```\n## 検証結果\n```\n" + FULL_BODY.replace("## 検証結果\n", "")
        result = check_pr_template.check_pr_template(
            body=body, title="feat(ci): PRテンプレ検査を追加する", template_text=TEMPLATE
        )
        self.assertEqual(result["missing_headings"], ["## 検証結果"])

    def test_botのPRはskipする(self) -> None:
        result = check_pr_template.check_pr_template(
            body="", title="", template_text=TEMPLATE, author="dependabot[bot]"
        )
        self.assertTrue(result["ok"])
        self.assertTrue(result["skipped"])

    def test_titleがConventional_Commits形式でないと落ちる(self) -> None:
        problems = check_pr_template.validate_title("PRテンプレ検査を追加")
        self.assertEqual(len(problems), 1)

    def test_titleの要約に日本語がないと落ちる(self) -> None:
        problems = check_pr_template.validate_title("feat(ci): add template check")
        self.assertEqual(len(problems), 1)

    def test_titleが空ならtitle検査はしない(self) -> None:
        self.assertEqual(check_pr_template.validate_title(""), [])


if __name__ == "__main__":
    unittest.main()
