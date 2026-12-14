"""Compare the editable deck with its rendered PDF and produce review images."""

import unicodedata
import xml.etree.ElementTree as ET
from pathlib import Path
from subprocess import check_output, run

from pptx import Presentation
from pptx.util import Pt


def clean(value):
    return "".join(unicodedata.normalize("NFKC", value).split()).replace("’", "'")


def reading_order(words):
    """Sort words into rows, then left to right.

    The PDF stores an italic comment apart from the code before it on the same
    line, so the stored order does not always match the reading order.
    """
    rows = []
    for word in sorted(words, key=lambda w: float(w.get("yMin")) + float(w.get("yMax"))):
        top, bottom = float(word.get("yMin")), float(word.get("yMax"))
        middle = (top + bottom) / 2
        if rows and abs(middle - rows[-1][0]) < 0.4 * (bottom - top):
            rows[-1][1].append(word)
        else:
            rows.append((middle, [word]))
    return [w for _, row in rows for w in sorted(row, key=lambda w: float(w.get("xMin")))]


def validate(deck, pdf, count):
    slides = Presentation(deck).slides
    xml = check_output(["pdftotext", "-bbox", str(pdf), "-"])
    pages = ET.fromstring(xml).findall(".//{*}page")
    if len(pages) != len(slides) or len(slides) != count:
        raise ValueError("Slide and page counts disagree.")
    fonts = check_output(["pdffonts", str(pdf)], text=True)
    expected = ["Antonio", "OpenSans"]
    if any(shape.name == "code" for slide in slides for shape in slide.shapes):
        expected.append("FiraCode")
    for font in expected:
        if font not in fonts.replace(" ", ""):
            raise ValueError("Check embedded fonts. Missing " + font)
    for i, (slide, page) in enumerate(zip(slides, pages), 1):
        if any(abs(float(page.get(k)) - 810) > 0.2 for k in ("width", "height")):
            raise ValueError(f"Page {i} is not square at 810 points.")
        words = page.findall(".//{*}word")
        for word in words:
            if any(
                float(word.get(k)) < 0 or float(word.get(k)) > 810
                for k in ("xMin", "yMin", "xMax", "yMax")
            ):
                raise ValueError(f"Text extends past page {i}.")
        rendered = clean("".join(w.text or "" for w in reading_order(words)))
        for shape in slide.shapes:
            if min(shape.left, shape.top) < 0 or max(
                shape.left + shape.width, shape.top + shape.height
            ) > Pt(810.01):
                raise ValueError(f"Object outside page {i}. Check {shape.name}.")
            texts = []
            if shape.has_text_frame:
                texts = shape.text.splitlines()
            if shape.has_table:
                texts = [c.text for c in shape.table.iter_cells()]
            for t in texts:
                if clean(t) not in rendered:
                    raise ValueError(f"Missing or clipped text on page {i}: {t!r}")
    out = Path(pdf).parent / "previews"
    out.mkdir(exist_ok=True)
    run(["pdftoppm", "-png", "-scale-to", "1080", str(pdf), str(out / "slide")], check=True)
    print(f"Checked {count} editable slides and PDF pages. Inspect previews/ before delivery.")


if __name__ == "__main__":
    import sys

    path = Path(sys.argv[1]).resolve()
    validate(path, path.with_suffix(".pdf"), len(Presentation(path).slides))
