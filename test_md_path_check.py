import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).with_name("md_path_check.py")


class LinkCheckTests(unittest.TestCase):
    def check(self, markdown):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "real file.md").touch()
            (root / "README.md").write_text(markdown, encoding="utf-8")
            return subprocess.run(
                [sys.executable, str(SCRIPT), "."],
                cwd=root, capture_output=True, text=True,
            )

    def test_reports_missing_path_with_line_number(self):
        result = self.check("Intro\n[Guide](missing.md#start)\n")
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("README.md:2: missing.md", result.stdout)

    def test_accepts_encoded_path_and_ignores_urls_and_code(self):
        result = self.check(
            "[Guide](real%20file.md#start)\n[Guide](<real file.md>)\n"
            "[Web](https://example.com/help)\n[Heading](#intro)\n"
            "`[Example](missing.md)`\n"
            "```markdown\n[Example](missing.md)\n```\n"
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "")

    def test_reports_images_and_ignores_escaped_markup(self):
        result = self.check(r"\[Example](missing.md)" + "\n![Diagram](missing.png)\n")
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertEqual(result.stdout.strip(), "README.md:2: missing.png")

    def test_checks_single_line_reference_definitions(self):
        result = self.check(
            "[Guide][manual]\n\n"
            "[manual]: missing.md#start \"Guide\"\n"
            "[known]: <real file.md> 'Valid path'\n"
            "[web]: https://example.com/\n"
            "```markdown\n[example]: ignored.md\n```\n"
        )
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertEqual(result.stdout.strip(), "README.md:3: missing.md")
