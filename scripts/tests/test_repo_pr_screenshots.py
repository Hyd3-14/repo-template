from __future__ import annotations

import base64
import contextlib
import io
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from helpers import load_script

screenshots = load_script("repo-pr-screenshots")

PNG = b"\x89PNG\r\n\x1a\nfake"
JPEG = b"\xff\xd8\xfffake"
WEBP = b"RIFF\0\0\0\0WEBPfake"


class ScreenshotsTest(unittest.TestCase):
    def setUp(self) -> None:
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.shots = self.root / "shots"
        self.shots.mkdir()
        (self.shots / "a.png").write_bytes(PNG)
        (self.shots / "b & c.jpg").write_bytes(JPEG)
        (self.shots / "d.webp").write_bytes(WEBP)
        (self.shots / "memo.txt").write_text("対象外", encoding="utf-8")

    def run_main(self, *argv: str) -> tuple[int, str, str]:
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = screenshots.main(list(argv))
        return code, out.getvalue(), err.getvalue()

    def test_複数画像を自己完結HTMLに埋め込む(self) -> None:
        target = self.root / "gallery.html"
        code, _, err = self.run_main(str(self.shots), "--new-ui", "--out", str(target))
        self.assertEqual(code, 0, err)
        text = target.read_text(encoding="utf-8")
        for mime, data in (("png", PNG), ("jpeg", JPEG), ("webp", WEBP)):
            self.assertIn(f"data:image/{mime};base64,{base64.b64encode(data).decode()}", text)
        for expected in ('id="zoom-fit" checked', "zoom: 1.5", "zoom: 2", "color-scheme: light dark", 'id="file-2"'):
            self.assertIn(expected, text)
        self.assertIn("b &amp; c.jpg", text)
        self.assertNotIn("b & c.jpg", text)
        self.assertNotIn("<script", text)
        self.assertNotIn("memo.txt", text)

    def test_空入力と画像でない中身はエラーになる(self) -> None:
        empty = self.root / "empty"
        empty.mkdir()
        fake = self.root / "secret.png"
        fake.write_text("token", encoding="utf-8")
        for argv in ([], [str(empty)], [str(fake)], [str(self.shots / "memo.txt")], [str(self.root / "none.png")]):
            code, _, err = self.run_main(*argv, "--dry-run")
            self.assertEqual(code, 1, argv)
            self.assertTrue(err, argv)

    def test_dry_runはghを呼ばずにコマンドを表示する(self) -> None:
        with mock.patch.object(screenshots.subprocess, "run") as run:
            code, out, _ = self.run_main(str(self.shots), "--new-ui", "--pr", "12", "--dry-run")
        self.assertEqual(code, 0)
        run.assert_not_called()
        self.assertIn("gh pr-artifact publish 12 --name Screenshots", out)
        self.assertIn("--type embedded_html", out)

    def test_HTMLをPR_Artifactsへ公開する(self) -> None:
        done = subprocess.CompletedProcess([], 0)
        with mock.patch.object(screenshots.subprocess, "run", return_value=done) as run:
            code, _, _ = self.run_main(str(self.shots), "--new-ui", "--pr", "12", "--repo", "o/r", "--name", "UI", "--commit", "a" * 40)
        self.assertEqual(code, 0)
        command = run.call_args_list[-1].args[0]
        self.assertEqual(command[:7], ["gh", "pr-artifact", "publish", "12", "--name", "UI", "--body-file"])
        self.assertTrue(command[7].endswith(".html"))
        self.assertEqual(command[8:], ["--type", "embedded_html", "--repo", "o/r", "--commit", "a" * 40])

    def test_markdownは本文の参照と同じ画像を添付する(self) -> None:
        seen = {}

        def fake_run(command, **_kwargs):
            if "--body-file" in command:
                body = Path(command[command.index("--body-file") + 1])
                seen["body"] = body.read_text(encoding="utf-8")
                seen["attached"] = [Path(command[i + 1]) for i, arg in enumerate(command) if arg == "--attach"]
                seen["data"] = [path.read_bytes() for path in seen["attached"]]
            return subprocess.CompletedProcess(command, 0)

        with mock.patch.object(screenshots.subprocess, "run", side_effect=fake_run):
            code, _, _ = self.run_main(str(self.shots), "--new-ui", "--pr", "12", "--mode", "markdown")
        self.assertEqual(code, 0)
        self.assertEqual(seen["data"], [PNG, JPEG, WEBP])
        for path in seen["attached"]:
            self.assertIn(f"](<{path.name}>)", seen["body"])

    def test_拡張機能が無ければ導入方法を示して失敗する(self) -> None:
        missing = subprocess.CompletedProcess([], 1)
        with mock.patch.object(screenshots.subprocess, "run", return_value=missing) as run:
            code, _, err = self.run_main(str(self.shots), "--new-ui", "--pr", "12")
        self.assertEqual(code, 1)
        self.assertEqual(run.call_count, 1)
        self.assertIn("gh extension install github/gh-pr-artifact", err)

    def test_afterのみはエラーになりoutもghも実行しない(self) -> None:
        after_only = self.root / "after-only"
        after_only.mkdir()
        (after_only / "01-after-pc.png").write_bytes(PNG)
        target = self.root / "should-not-exist.html"
        with mock.patch.object(screenshots.subprocess, "run") as run:
            code, _, err = self.run_main(str(after_only), "--out", str(target), "--pr", "12")
        self.assertEqual(code, 1)
        self.assertIn("before", err)
        self.assertIn("--new-ui", err)
        self.assertFalse(target.exists())
        run.assert_not_called()

    def test_beforeのみはエラーになる(self) -> None:
        before_only = self.root / "before-only"
        before_only.mkdir()
        (before_only / "00-before-pc.png").write_bytes(PNG)
        code, _, err = self.run_main(str(before_only), "--dry-run")
        self.assertEqual(code, 1)
        self.assertIn("after", err)
        self.assertIn("--new-ui", err)

    def test_beforeとafterが揃っていればnew_ui不要で通る(self) -> None:
        flat = self.root / "flat"
        flat.mkdir()
        (flat / "00-before-pc.png").write_bytes(PNG)
        (flat / "01-after-pc.png").write_bytes(PNG)
        code, _, err = self.run_main(str(flat), "--dry-run")
        self.assertEqual(code, 0, err)

        nested = self.root / "nested"
        (nested / "before").mkdir(parents=True)
        (nested / "after").mkdir(parents=True)
        (nested / "before" / "home.png").write_bytes(PNG)
        (nested / "after" / "home.png").write_bytes(PNG)
        code, _, err = self.run_main(str(nested), "--dry-run")
        self.assertEqual(code, 0, err)

    def test_afterのみでもnew_ui指定なら通る(self) -> None:
        after_only = self.root / "after-only-ok"
        after_only.mkdir()
        (after_only / "01-after-pc.png").write_bytes(PNG)
        code, _, err = self.run_main(str(after_only), "--new-ui", "--dry-run")
        self.assertEqual(code, 0, err)


if __name__ == "__main__":
    unittest.main()
