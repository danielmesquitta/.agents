"""Exercise draft checks without making images, slides or network requests."""

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

BUILDER = Path(__file__).resolve().parents[1] / "scripts" / "build_post.py"
HIGHLIGHTER = BUILDER.with_name("highlight.mjs")
GO = """type Light int

// Reports a known state.
func (l Light) Valid() bool {
\treturn l < 3 && name[l] != "(none)"
}"""


class DraftTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.draft = Path(folder.name) / "content.json"
        self.data = {
            "slug": "test-carousel",
            "cover": {
                "title": ["RUST"],
                "accent": ["OWNERSHIP"],
                "concepts": ["A", "B", "C", "D", "E"],
            },
            "slides": [
                {
                    "title": "Move a string",
                    "blocks": [
                        "A **move** transfers ownership.",
                        {"language": "rust", "code": 'let s = String::from("hello");\nlet t = s;'},
                    ],
                }
            ],
            "sources": ["https://doc.rust-lang.org/book/ch04-01-what-is-ownership.html"],
        }

    def invoke(self, *args, ok=False):
        self.draft.write_text(json.dumps(self.data))
        result = subprocess.run(
            [sys.executable, str(BUILDER), str(self.draft), *args],
            check=False,
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 0 if ok else 1, result.stderr)
        self.assertFalse(list(self.draft.parent.glob("*.pdf")))
        self.assertFalse(list(self.draft.parent.glob("*.pptx")))
        return result.stdout if ok else result.stderr

    def test_separate_decisions(self):
        review = self.invoke(ok=True).split()[2].rstrip(".")
        self.assertEqual(list(self.draft.parent.iterdir()), [self.draft])
        self.assertIn("Build needs approval", self.invoke("--cover", "1"))
        self.assertIn("Build needs approval", self.invoke("--approved-draft", review))
        self.assertIn("cover-3.png", self.invoke("--approved-draft", review, "--cover", "3"))
        self.data["slides"][0]["title"] = "Different copy"
        self.assertIn(
            "Build needs approval", self.invoke("--approved-draft", review, "--cover", "3")
        )

    def test_duplication(self):
        self.data["cover"]["concepts"][-1] = " a "
        self.assertIn("five distinct", self.invoke())

    def test_overflow(self):
        self.data["slides"][0]["blocks"][1]["code"] = "x" * 100
        self.assertIn("Shorten the code", self.invoke())
        self.data["slides"][0]["blocks"] = ["Long paragraph. " * 80]
        self.assertIn("too much content", self.invoke())

    def test_missing_rights(self):
        review = self.invoke(ok=True).split()[2].rstrip(".")
        root = self.draft.parent
        (root / "assets").mkdir()
        (root / "assets/cover-1.png").touch()
        (root / "assets.json").write_text(json.dumps({"assets/cover-1.png": {"kind": "web"}}))
        self.assertIn("license", self.invoke("--approved-draft", review, "--cover", "1"))

    def test_code_language(self):
        code = self.data["slides"][0]["blocks"][1]
        code["language"] = "cobol"
        self.assertIn("Unknown code language", self.invoke())
        code["language"] = "text"
        self.invoke(ok=True)
        result = subprocess.run(
            [sys.executable, str(BUILDER), str(self.draft)],
            check=False,
            capture_output=True,
            text=True,
        )
        self.assertIn("Slide 1: the text code has one color", result.stderr)


class HighlightTests(unittest.TestCase):
    def colors(self, language, code, dark):
        result = subprocess.run(
            [shutil.which("node"), str(HIGHLIGHTER)],
            input=json.dumps({"language": language, "code": code, "dark": dark}),
            check=True,
            capture_output=True,
            text=True,
        )
        lines = json.loads(result.stdout)["lines"]
        self.assertEqual("\n".join("".join(span[0] for span in row) for row in lines), code)
        found = {}
        for row in lines:
            for text, color, italic in row:
                for word in text.split():
                    found.setdefault(word, (color, italic))
        return found

    def test_dark_slides_use_dark_plus(self):
        found = self.colors("go", GO, True)
        expected = {
            "type": "569CD6",
            "Light": "4EC9B0",
            "Valid": "DCDCAA",
            "return": "C586C0",
            "3": "B5CEA8",
            '"(none)"': "CE9178",
        }
        for word, color in expected.items():
            self.assertEqual(found[word], (color, False), word)
        self.assertEqual(found["//"][0], "6A9955")

    def test_light_slides_use_one_light(self):
        found = self.colors("go", GO, False)
        expected = {
            "type": "A626A4",
            "Light": "C18401",
            "Valid": "4078F2",
            "return": "A626A4",
            "3": "986801",
            '"(none)"': "50A14F",
        }
        for word, color in expected.items():
            self.assertEqual(found[word], (color, False), word)
        self.assertEqual(found["//"], ("A0A1A7", True))

    def test_brackets_change_color_with_depth(self):
        found = self.colors("rust", 'f(g[0], "(x)"); // (y', True)
        self.assertEqual(found["f"][0], "DCDCAA")
        self.assertEqual(found["("][0], "FFD700")
        self.assertEqual(found["["][0], "DA70D6")
        # Brackets inside a string or a comment keep the string or comment color.
        self.assertEqual(found['"(x)"'][0], "CE9178")
        self.assertEqual(found["(y"][0], "6A9955")

    def test_every_listed_language_has_colors(self):
        samples = {
            "rust": "fn main() { let n: u8 = 1; }",
            "sql": "SELECT id FROM users WHERE age > 18;",
            "bash": "curl -s https://example.com | jq .name",
            "json": '{"name": "queue", "size": 2}',
            "yaml": "name: queue\nsize: 2",
            "toml": '[package]\nname = "queue"',
            "python": "def size(q: list) -> int:\n    return len(q)",
            "typescript": "const size = (q: number[]): number => q.length;",
            "c": "int main(void) { return 0; }",
            "docker": "FROM golang:1.25\nRUN go build ./...",
            "proto": "message Job { string id = 1; }",
        }
        for language, code in samples.items():
            for dark in (True, False):
                found = self.colors(language, code, dark)
                self.assertGreater(len({color for color, _ in found.values()}), 1, language)


if __name__ == "__main__":
    unittest.main()
