"""Exercise draft checks without making images, slides or network requests."""

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from importlib.util import find_spec
from pathlib import Path

if find_spec("pptx"):
    from pptx.enum.dml import MSO_FILL

DRAWING = "http://schemas.openxmlformats.org/drawingml/2006/main"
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
            "repository": {
                "name": "test-carousel",
                "description": "Runnable examples of a move in Rust.",
                "examples": ["examples/01_move.rs: a move transfers ownership (slide 01)"],
            },
        }

    def make_repo(self, *skip):
        """Create the files every example repository needs, except the ones in skip."""
        for name in ("README.md", "LICENSE", "Makefile", ".github/workflows/ci.yml"):
            if name not in skip:
                path = self.draft.parent / "repo" / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.touch()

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
        self.make_repo()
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
        self.make_repo()
        (root / "assets").mkdir()
        (root / "assets/cover-1.png").touch()
        (root / "assets.json").write_text(json.dumps({"assets/cover-1.png": {"kind": "web"}}))
        self.assertIn("license", self.invoke("--approved-draft", review, "--cover", "1"))

    def test_repository_plan(self):
        review = self.invoke(ok=True)
        self.assertIn("https://github.com/danielmesquitta/test-carousel", review)
        self.assertIn("• examples/01_move.rs", review)
        first = review.split()[2]
        self.data["repository"]["examples"].append("examples/02_clone.rs: a clone (slide 02)")
        self.assertNotEqual(first, self.invoke(ok=True).split()[2])
        self.data["repository"]["name"] = "Test_Carousel"
        self.assertIn("repository name", self.invoke())
        self.data["repository"]["name"] = "test-carousel"
        self.data["repository"]["description"] = "x" * 351
        self.assertIn("350 characters", self.invoke())
        self.data["repository"]["description"] = "Runnable examples."
        self.data["repository"]["examples"] = []
        self.assertIn("List the examples", self.invoke())
        del self.data["repository"]
        self.assertIn("Plan the example repository", self.invoke())

    def test_repository_skip(self):
        self.data["repository"] = {"skip": "The post compares two team processes."}
        self.assertIn("None. The post compares", self.invoke(ok=True))
        self.data["repository"] = {"skip": " "}
        self.assertIn("give only a reason", self.invoke())

    def test_repository_files(self):
        review = self.invoke(ok=True).split()[2].rstrip(".")
        build = ("--approved-draft", review, "--cover", "1")
        self.assertIn("repo/README.md, repo/LICENSE", self.invoke(*build))
        self.make_repo("Makefile")
        error = self.invoke(*build)
        self.assertIn("repo/Makefile", error)
        self.assertNotIn("repo/README.md", error)
        self.make_repo()
        self.assertIn("cover-1.png", self.invoke(*build))
        self.data["repository"] = {"skip": "No useful example exists."}
        review = self.invoke(ok=True).split()[2].rstrip(".")
        self.assertIn("cover-1.png", self.invoke("--approved-draft", review, "--cover", "1"))

    def test_list(self):
        self.data["slides"][0]["blocks"] = [{"list": ["**Wait.** Block the sender.", "Drop it."]}]
        self.assertIn("• **Wait.** Block the sender.", self.invoke(ok=True))
        self.data["slides"][0]["blocks"] = [{"list": []}]
        self.assertIn("Give a list", self.invoke())

    def test_ordered_list(self):
        steps = {"list": ["Read the value.", "Write the value."], "ordered": True, "start": 3}
        self.data["slides"][0]["blocks"] = [steps]
        review = self.invoke(ok=True)
        self.assertIn("3. Read the value.", review)
        self.assertIn("4. Write the value.", review)
        del steps["ordered"]
        self.assertIn("numbered list", self.invoke())
        steps.update(ordered="yes", start=1)
        self.assertIn("numbered list", self.invoke())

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


@unittest.skipUnless(find_spec("pptx"), "needs python-pptx")
class TableTests(unittest.TestCase):
    def cells(self, dark):
        sys.path.insert(0, str(BUILDER.parent))
        self.addCleanup(sys.path.remove, str(BUILDER.parent))
        from pptx import Presentation

        import layout

        deck = Presentation()
        slide = deck.slides.add_slide(deck.slide_layouts[6])
        rows = [["A", "B"], ["1", "2"], ["3", "4"]]
        layout.table(slide, rows, 24, 100, 144, dark)
        grid = slide.shapes[0].table
        return [[grid.cell(i, j) for j in range(2)] for i in range(3)]

    def line(self, cell, side):
        found = cell._tc.tcPr.find(f"{{{DRAWING}}}ln{side}")
        color = found.find(f".//{{{DRAWING}}}srgbClr")
        return None if color is None else color.get("val")

    def test_table_colors(self):
        styles = (
            (False, "F1F1F1", "FFFFFF", "D5D5D5"),
            (True, "342F2F", "2B2526", "252020"),
        )
        for dark, shaded, plain, rule in styles:
            cells = self.cells(dark)
            # Every row is solid. The header and every second body row are shaded.
            for i, color in enumerate((shaded, plain, shaded)):
                for cell in cells[i]:
                    self.assertEqual(cell.fill.type, MSO_FILL.SOLID)
                    self.assertEqual(str(cell.fill.fore_color.rgb), color)
            # Only the line between the two columns is drawn.
            for left, right in cells:
                self.assertEqual(self.line(left, "R"), rule)
                self.assertEqual(self.line(right, "L"), rule)
                for cell, sides in ((left, "LTB"), (right, "RTB")):
                    for side in sides:
                        self.assertIsNone(self.line(cell, side))


@unittest.skipUnless(find_spec("pptx"), "needs python-pptx")
class ListTests(unittest.TestCase):
    def test_only_the_first_line_of_an_item_has_a_bullet(self):
        sys.path.insert(0, str(BUILDER.parent))
        self.addCleanup(sys.path.remove, str(BUILDER.parent))
        from pptx import Presentation

        import layout

        long = "A long item that needs more than one line on the slide to fit all of its words."
        items = [layout.wrap(t, layout.SANS, 32, 600) for t in ("Short item.", long)]
        self.assertGreater(len(items[1]), 1)
        deck = Presentation()
        slide = deck.slides.add_slide(deck.slide_layouts[6])
        layout.bullets(slide, items, None, 100, 32, "FFFFFF", 300)
        marks = [
            p._p.pPr.find(f"{{{DRAWING}}}buChar") is not None
            for p in slide.shapes[0].text_frame.paragraphs
        ]
        self.assertEqual(marks, [True, True] + [False] * (len(items[1]) - 1))

    def test_an_ordered_list_writes_its_numbers_as_text(self):
        sys.path.insert(0, str(BUILDER.parent))
        self.addCleanup(sys.path.remove, str(BUILDER.parent))
        from pptx import Presentation

        import layout

        long = "A long step that needs more than one line on the slide to fit all of its words."
        items = [layout.wrap(t, layout.SANS, 32, 580) for t in ("Short step.", long)]
        deck = Presentation()
        slide = deck.slides.add_slide(deck.slide_layouts[6])
        layout.bullets(slide, items, ["9.", "10."], 100, 32, "FFFFFF", 300)
        paragraphs = slide.shapes[0].text_frame.paragraphs
        starts = [p.runs[0].text for p in paragraphs]
        self.assertEqual(starts[:2], ["9.\t", "10.\t"])
        # The numbers are always bold, even when the item text is not.
        self.assertTrue(all(p.runs[0].font.bold for p in paragraphs[:2]))
        self.assertFalse(paragraphs[0].runs[1].font.bold)
        self.assertFalse(any(s.endswith("\t") for s in starts[2:]))
        # The text starts after the widest number, and no paragraph has a bullet.
        indent = layout.list_indent(32, ["9.", "10."])
        self.assertGreater(indent, layout.width("10.", layout.SANS, 32, True))
        for p in paragraphs:
            self.assertEqual(p._p.pPr.get("marL"), str(layout.Pt(indent)))
            self.assertIsNone(p._p.pPr.find(f"{{{DRAWING}}}buChar"))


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
