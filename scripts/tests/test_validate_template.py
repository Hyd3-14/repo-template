from __future__ import annotations

import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
# validate-template自身の走査に引っかからないよう、実行時に組み立てる。
LEGACY_REFERENCE = "size" + ": s\n"


class ValidateTemplateScanTest(unittest.TestCase):
    """validate-templateの旧label走査が依存物と生成物を読まないことを確かめる。"""

    def setUp(self) -> None:
        self.directory = tempfile.TemporaryDirectory()
        self.root = Path(self.directory.name) / "repo"
        shutil.copytree(
            REPO_ROOT,
            self.root,
            ignore=shutil.ignore_patterns(".git", "node_modules", "dist", "__pycache__"),
        )

    def tearDown(self) -> None:
        self.directory.cleanup()

    def write(self, relative: str, content: str = LEGACY_REFERENCE) -> None:
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")

    def validate(self) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            ["./scripts/validate-template"],
            cwd=self.root,
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            check=False,
        )

    def test_node_modulesとdistの旧label参照では失敗しない(self) -> None:
        self.write("node_modules/mdast-util-to-hast/readme.md")
        self.write("dist/assets/readme.md")

        completed = self.validate()

        self.assertEqual(completed.returncode, 0, completed.stdout)

    def test_repository直下の旧label参照は引き続き検出する(self) -> None:
        self.write("notes.md")

        completed = self.validate()

        self.assertNotEqual(completed.returncode, 0)
        self.assertIn("旧label参照が残っています", completed.stdout)

    def test_renovateのextendsが共有プリセットでなければ失敗する(self) -> None:
        self.write(
            "renovate.json",
            '{"extends": ["config:recommended"]}\n',
        )

        completed = self.validate()

        self.assertNotEqual(completed.returncode, 0)
        self.assertIn("github>Hyd3-14/ci", completed.stdout)

    def test_renovateのJSONが不正なら失敗する(self) -> None:
        self.write("renovate.json", "{not json\n")

        completed = self.validate()

        self.assertNotEqual(completed.returncode, 0)
        self.assertIn("renovate.jsonが有効なJSONではありません", completed.stdout)

    def test_Dependabot設定が残っていれば失敗する(self) -> None:
        self.write(".github/dependabot.yml", "version: 2\n")

        completed = self.validate()

        self.assertNotEqual(completed.returncode, 0)
        self.assertIn("Dependabot設定が残っています", completed.stdout)

    def replace_in_static_checks(self, old: str, new: str) -> None:
        relative = ".github/workflows/github-actions-static-checks.yml"
        content = (self.root / relative).read_text(encoding="utf-8")
        self.assertIn(old, content)
        self.write(relative, content.replace(old, new))

    def test_静的検査のjob名が必須check名と違えば失敗する(self) -> None:
        self.replace_in_static_checks(
            "    name: GitHub Actions Static Checks\n",
            "    name: static-checks\n",
        )

        completed = self.validate()

        self.assertNotEqual(completed.returncode, 0)
        self.assertIn("必須check名", completed.stdout)

    def test_静的検査が共有actionを呼ばず3toolのjobも無ければ失敗する(self) -> None:
        self.replace_in_static_checks(
            "Hyd3-14/ci/actions/github-actions-static-checks@",
            "Hyd3-14/ci/actions/other@",
        )

        completed = self.validate()

        self.assertNotEqual(completed.returncode, 0)
        self.assertIn("arbitre jobが必要です", completed.stdout)


if __name__ == "__main__":
    unittest.main()
