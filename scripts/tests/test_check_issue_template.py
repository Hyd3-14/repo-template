from __future__ import annotations

import unittest
from pathlib import Path

from helpers import load_script

check_issue_template = load_script("check-issue-template")

FORMS_DIR = Path(__file__).resolve().parent.parent.parent.joinpath(
    ".github", "ISSUE_TEMPLATE"
)
FORMS = check_issue_template.load_forms(FORMS_DIR)

FEATURE_BODY = """### 背景

課題がある。

### 提案

直す。

### 完了条件

- [ ] 直っている。

### 依存メモ

なし

### 補足

なし
"""


class LoadFormsTest(unittest.TestCase):
    def test_全FormをType名で引ける(self) -> None:
        self.assertEqual(
            set(FORMS),
            {"bug", "feature", "chore", "documentation", "test", "security"},
        )

    def test_featureの項目と必須フラグを読む(self) -> None:
        fields = {field.label: field.required for field in FORMS["feature"].fields}
        self.assertEqual(
            fields,
            {"背景": True, "提案": True, "完了条件": True, "依存メモ": False, "補足": False},
        )


class CheckIssueTemplateTest(unittest.TestCase):
    def test_見出しと必須項目が揃った本文は通る(self) -> None:
        result = check_issue_template.check_issue_template(
            body=FEATURE_BODY, type_name="Feature", forms=FORMS
        )
        self.assertTrue(result["ok"])
        self.assertEqual(result["problems"], [])

    def test_見出しが欠けた本文は不足を列挙する(self) -> None:
        body = FEATURE_BODY.replace("### 提案\n\n直す。\n\n", "")
        result = check_issue_template.check_issue_template(
            body=body, type_name="Feature", forms=FORMS
        )
        self.assertFalse(result["ok"])
        self.assertIn("必須の見出しがありません: ### 提案", result["problems"])

    def test_必須項目が空だと落ちる(self) -> None:
        body = FEATURE_BODY.replace("課題がある。", "<!-- コメントだけ -->")
        result = check_issue_template.check_issue_template(
            body=body, type_name="Feature", forms=FORMS
        )
        self.assertFalse(result["ok"])
        self.assertIn("必須項目が空です: ### 背景", result["problems"])

    def test_任意項目が空でも通る(self) -> None:
        body = FEATURE_BODY.replace("### 補足\n\nなし", "### 補足")
        result = check_issue_template.check_issue_template(
            body=body, type_name="Feature", forms=FORMS
        )
        self.assertTrue(result["ok"])

    def test_Type未設定のIssueはskipする(self) -> None:
        result = check_issue_template.check_issue_template(
            body="", type_name="", forms=FORMS
        )
        self.assertTrue(result["ok"])
        self.assertTrue(result["skipped"])

    def test_botのIssueはskipする(self) -> None:
        result = check_issue_template.check_issue_template(
            body="", type_name="Feature", forms=FORMS, author="renovate[bot]"
        )
        self.assertTrue(result["ok"])
        self.assertTrue(result["skipped"])

    def test_フィードバックコメントにマーカーと不足が入る(self) -> None:
        result = check_issue_template.check_issue_template(
            body="", type_name="Feature", forms=FORMS
        )
        comment = check_issue_template.build_comment(result, "Feature")
        self.assertIn(check_issue_template.FEEDBACK_COMMENT_MARKER, comment)
        self.assertIn("### 背景", comment)


if __name__ == "__main__":
    unittest.main()
