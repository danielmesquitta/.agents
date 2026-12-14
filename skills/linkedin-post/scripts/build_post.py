#!/usr/bin/env python3
"""Check a carousel draft or build the approved post."""

import argparse
import hashlib
import json
import os
import re
import sys
import tempfile
from importlib.util import find_spec
from pathlib import Path
from subprocess import SubprocessError

sys.dont_write_bytecode = True
try:
    if not find_spec("pptx"):
        raise ImportError
    from PIL import Image
except ImportError:
    runtime = (
        Path.home() / ".cache/codex-runtimes/codex-primary-runtime/dependencies/python/bin/python3"
    )
    if runtime.is_file() and runtime.resolve() != Path(sys.executable).resolve():
        os.execv(runtime, [str(runtime), "-B", *sys.argv])
    sys.exit("Use Python with python-pptx and Pillow installed.")

from export_pdf import export
from layout import AUTHOR, CLOSING, FOOTER, compose, plan, tokens
from validate_post import validate


GITHUB = "https://github.com/danielmesquitta"
# Every example repository has these files. The builder checks them before it builds.
REPO_FILES = ("README.md", "LICENSE", "Makefile", ".github/workflows/ci.yml")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def check_repository(data):
    """Check the plan for the public example repository, or the reason to skip it."""
    repo = data.get("repository")
    require(
        isinstance(repo, dict),
        'Plan the example repository under "repository", or give {"skip": "<reason>"}.',
    )
    if "skip" in repo:
        require(
            isinstance(repo["skip"], str) and repo["skip"].strip() and len(repo) == 1,
            "To skip the repository, give only a reason.",
        )
        return
    name = repo.get("name")
    require(
        isinstance(name, str)
        and len(name) <= 100
        and re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", name),
        "Use a lowercase, hyphenated repository name of at most 100 characters.",
    )
    text = repo.get("description")
    require(
        isinstance(text, str) and text.strip() and len(text) <= 350 and "\n" not in text,
        "Describe the repository in one line of at most 350 characters.",
    )
    examples = repo.get("examples")
    require(
        isinstance(examples, list)
        and examples
        and all(isinstance(x, str) and x.strip() for x in examples),
        "List the examples of the repository.",
    )


def check_repo_files(root, data):
    """Check that the local copy of the repository is ready. This does not run its code."""
    if "skip" in data["repository"]:
        return
    missing = [name for name in REPO_FILES if not (root / "repo" / name).is_file()]
    require(not missing, "The example repository needs repo/" + ", repo/".join(missing) + ".")


def draft_id(data):
    raw = json.dumps(data, sort_keys=True, ensure_ascii=False).encode()
    return hashlib.sha256(raw).hexdigest()[:12]


def check(data):
    require(
        re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", data["slug"]), "Use a lowercase, hyphenated slug."
    )
    cover = data["cover"]
    for key in ("title", "accent", "concepts"):
        rows = cover[key]
        require(
            isinstance(rows, list) and rows and all(isinstance(x, str) and x.strip() for x in rows),
            f"Give cover.{key} a list of nonempty strings.",
        )
    names = {x.strip().casefold() for x in cover["concepts"]}
    require(len(names) == len(cover["concepts"]) == 5, "Propose five distinct cover concepts.")
    require(
        isinstance(data["sources"], list)
        and data["sources"]
        and all(isinstance(x, str) and x.strip() for x in data["sources"]),
        "List your technical sources.",
    )
    check_repository(data)
    require(
        isinstance(data["slides"], list) and 1 <= len(data["slides"]) <= 99, "Supply body slides."
    )
    for slide in data["slides"]:
        require(
            slide["title"].strip() and isinstance(slide["blocks"], list) and slide["blocks"],
            "Each slide needs a title and body.",
        )
        for b in slide["blocks"]:
            if isinstance(b, str):
                require(
                    b.strip() and b.count("**") % 2 == 0, "Check paragraph text and **bold** pairs."
                )
                continue
            require(
                isinstance(b, dict) and len(set(b) & {"code", "image", "table", "list"}) == 1,
                "Each block needs a paragraph, list, code, image or table.",
            )
            if "image" in b:
                require(
                    re.fullmatch(r"assets/[A-Za-z0-9_-]+\.(png|jpe?g)", b["image"])
                    and b["alt"].strip()
                    and 70 <= b.get("height", 240) <= 460,
                    "Use a local image under assets/, alt text and a height of 70–460.",
                )
            if "code" in b:
                require(
                    b["code"].strip() and re.fullmatch(r"[a-zA-Z0-9_+.-]+", b["language"]),
                    "Supply code and its language, such as go, rust, sql or bash.",
                )
            if "list" in b:
                require(
                    isinstance(b["list"], list)
                    and b["list"]
                    and all(
                        isinstance(x, str) and x.strip() and x.count("**") % 2 == 0
                        for x in b["list"]
                    ),
                    "Give a list one or more nonempty strings. Check **bold** pairs.",
                )
                require(
                    isinstance(b.get("ordered", False), bool)
                    and type(b.get("start", 1)) is int
                    and b.get("start", 1) >= 1
                    and ("start" not in b or b.get("ordered")),
                    'Use "ordered": true for a numbered list. '
                    'Only a numbered list can have "start", a whole number from 1.',
                )
            if "table" in b:
                rows = b["table"]
                require(
                    isinstance(rows, list)
                    and len(rows) > 1
                    and len(rows[0]) >= 2
                    and all(
                        isinstance(row, list)
                        and len(row) == len(rows[0])
                        and all(isinstance(x, str) for x in row)
                        for row in rows
                    ),
                    "Use a rectangular table of strings with a header and at least one data row.",
                )
    return plan(data)


def code_notes(data):
    """List code blocks that came back with no syntax colors, so a person can check them."""
    notes = []
    for n, slide in enumerate(data["slides"], 1):
        for b in slide["blocks"]:
            if not isinstance(b, dict) or "code" not in b:
                continue
            rows = tokens(b["language"], b["code"].expandtabs(4).rstrip("\n"), bool(n % 2))
            if len({span[2] for row in rows for span in row}) < 2:
                notes.append(
                    f"Slide {n}: the {b['language']} code has one color. "
                    "Check the language name. Use text only for output."
                )
    return notes


def load_art(root, data, number):
    choices = [f"assets/cover-{number}.{ext}" for ext in ("png", "jpg", "jpeg")]
    matches = [x for x in choices if (root / x).is_file()]
    require(len(matches) == 1, f"Supply one selected cover, e.g. {choices[0]}.")
    records = json.loads((root / "assets.json").read_text())
    paths = [matches[0]] + [
        b["image"]
        for slide in data["slides"]
        for b in slide["blocks"]
        if isinstance(b, dict) and "image" in b
    ]
    for path in paths:
        record = records[path]
        require(
            record["kind"] in {"generated", "user", "original", "web"},
            f"Unknown origin for {path}.",
        )
        if record["kind"] == "web":
            require(
                all(record.get(k, "").strip() for k in ("source", "author", "license", "changes"))
                and record["source"].startswith(("https://", "http://")),
                f"Check the source, author, license and changes for {path}.",
            )
        with Image.open(root / path) as pic:
            pic.verify()
    return matches[0], records


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("draft", type=Path)
    parser.add_argument("--approved-draft", help="Review ID of the draft the user approved")
    parser.add_argument("--cover", type=int, choices=range(1, 6), help="User's cover choice")
    args = parser.parse_args()
    root = args.draft.resolve().parent
    data = json.loads(args.draft.read_text(encoding="utf-8"))
    layout = check(data)
    review = draft_id(data)
    for note in code_notes(data):
        print(note, file=sys.stderr)
    if args.approved_draft is None and args.cover is None:
        print(f"Review ID {review}. Draft only. No artwork or slides created.")
        print(FOOTER, *data["cover"]["title"], *data["cover"]["accent"], "BY " + AUTHOR, sep="\n")
        for n, slide in enumerate(data["slides"], 1):
            print(f"\n{n:02}  {slide['title']}")
            for b in slide["blocks"]:
                if isinstance(b, str):
                    print(b)
                elif "code" in b:
                    print(b["language"], b["code"], sep="\n")
                elif "image" in b:
                    print("Planned image —", b["alt"])
                elif "list" in b:
                    for n, item in enumerate(b["list"], b.get("start", 1)):
                        print(f"{n}." if b.get("ordered") else "•", item)
                else:
                    for row in b["table"]:
                        print(" | ".join(row))
        print("\n", *CLOSING, AUTHOR, "\nCover concepts", sep="\n")
        for n, concept in enumerate(data["cover"]["concepts"], 1):
            print(n, concept)
        print("Sources", *data["sources"], sep="\n")
        repo = data["repository"]
        if "skip" in repo:
            print("Repository", "None. " + repo["skip"], sep="\n")
        else:
            print(
                "Repository",
                f"{GITHUB}/{repo['name']} (public, created after approval)",
                repo["description"],
                *("• " + x for x in repo["examples"]),
                sep="\n",
            )
        return
    require(
        args.approved_draft == review and args.cover is not None,
        "Build needs approval of the current draft and a cover choice. Run without flags to review.",
    )
    check_repo_files(root, data)
    cover, records = load_art(root, data, args.cover)
    slug = data["slug"]
    with tempfile.TemporaryDirectory(dir=root) as folder:
        stage = Path(folder)
        deck = stage / (slug + ".pptx")
        compose(data, layout, root, cover, args.cover, records).save(deck)
        pdf = export(deck)
        validate(deck, pdf, len(data["slides"]) + 2)
        previews = root / "previews"
        previews.mkdir(exist_ok=True)
        for old in previews.glob("slide-*.png"):
            if (
                re.fullmatch(r"slide-[0-9]+\.png", old.name)
                and not (stage / "previews" / old.name).exists()
            ):
                old.unlink()
        for page in (stage / "previews").glob("*.png"):
            page.replace(previews / page.name)
        for path in (deck, pdf):
            print(path.replace(root / path.name))


if __name__ == "__main__":
    try:
        main()
    except (
        ValueError,
        KeyError,
        TypeError,
        AttributeError,
        IndexError,
        OSError,
        RuntimeError,
        SubprocessError,
    ) as exc:
        sys.exit(f"Cannot build post. {exc}")
