"""Measure the draft against Daniel's template and draw editable PowerPoint elements."""

import json
import re
import shutil
import subprocess
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageFont
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import MSO_ANCHOR, MSO_AUTO_SIZE, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Pt

ASSETS = Path(__file__).resolve().parents[1] / "assets"
BLUE, DARK, WHITE = "37B5FF", "2A2525", "FFFFFF"
SANS, HEAD, CODE = "Open Sans", "Antonio", "Fira Code"
FOOTER = "DANIELMESQUITTA.COM"
AUTHOR = "DANIEL MESQUITA"
CLOSING = ["DONT FORGET TO", "LIKE, SHARE AND", "SAVE IF YOU LIKE", "THIS POST"]
# Table colors: (shaded row, plain row, column line). The shaded fills are measured in
# Daniel's Canva posts. Daniel asked for two changes from those posts: a softer column line
# on light slides, and a solid fill on the plain rows so the background waves do not show
# through. The plain fill on dark slides is the color of the dark background.
TABLE_LIGHT = ("F1F1F1", "FFFFFF", "D5D5D5")
TABLE_DARK = ("342F2F", "2B2526", "252020")
TABLE_RULE_WIDTH = 2.25  # points


@lru_cache(None)
def face(family, size, bold):
    filename = family.replace(" ", "") + ("-Bold" if bold else "-Regular") + ".ttf"
    return ImageFont.truetype(str(ASSETS / "fonts" / filename), size)


def width(text, family, size, bold=False):
    return face(family, size, bold).getlength(text)


def wrap(value, family, size, max_width):
    lines = []
    for para in value.split("\n"):
        if not para.strip():
            continue
        # A word can change weight in the middle, as the comma does in "**two**,".
        # Keep its parts together, so a line never starts with that comma.
        words = []
        for i, chunk in enumerate(para.split("**")):
            bold = bool(i % 2) or family == HEAD
            for n, piece in enumerate(re.findall(r"\S+|\s+", chunk)):
                # No space on either side of the "**" mark: the same word goes on.
                if n == 0 and words and not piece.isspace() and not words[-1][0][0].isspace():
                    words[-1].append((piece, bold, None))
                else:
                    words.append([(piece, bold, None)])
        line = []
        for word in words:
            text = "".join(t for t, _, _ in word)
            if sum(width(s, family, size, b) for s, b, _ in line + word) > max_width:
                if not line:
                    raise ValueError(f"Shorten the word {text}.")
                if line[-1][0].isspace():
                    line.pop()
                lines.append(line)
                line = []
            if not line and text.isspace():
                continue
            if sum(width(s, family, size, b) for s, b, _ in word) > max_width:
                raise ValueError(f"Shorten the word {text}.")
            for span in word:
                if line and line[-1][1] == span[1]:
                    line[-1] = (line[-1][0] + span[0], span[1], None)
                else:
                    line.append(span)
        if line:
            lines.append(line)
    return lines


def node():
    """Find Node.js, which runs the bundled highlighter."""
    found = shutil.which("node")
    if found:
        return found
    home = Path.home()
    extra = [home / ".cache/codex-runtimes/codex-primary-runtime/dependencies/node/bin/node"]
    extra += sorted(home.glob(".nvm/versions/node/*/bin/node"), reverse=True)
    for path in extra:
        if path.is_file():
            return str(path)
    raise RuntimeError("Install Node.js 20 or later. The code highlighter needs it.")


@lru_cache(256)
def tokens(lang, source, dark):
    """Color the code as VS Code does. Dark slides use Dark+, light slides use One Light."""
    result = subprocess.run(
        [node(), str(Path(__file__).with_name("highlight.mjs"))],
        input=json.dumps({"language": lang, "code": source, "dark": dark}),
        text=True,
        capture_output=True,
        check=False,
        timeout=60,
    )
    if result.returncode:
        raise ValueError(result.stderr.strip() or "The code highlighter failed.")
    lines = [
        [(text, False, color, italic) for text, color, italic in row]
        for row in json.loads(result.stdout)["lines"]
    ]
    if "\n".join("".join(span[0] for span in row) for row in lines) != source:
        raise ValueError("The code highlighter changed the source. Try language 'text'.")
    return lines


def plan(data):
    c = data["cover"]
    rows = c["title"] + c["accent"]
    if len(rows) > 5:
        raise ValueError("Use at most five headline lines.")
    size = next(
        (s for s in range(88, 61, -1) if max(width(t, HEAD, s, True) for t in rows) <= 650), None
    )
    if not size:
        raise ValueError("Split the cover headline into shorter lines.")
    step = round(size * 1.13)
    # Keep the headline low, close to the picture, as on Daniel's Canva covers.
    top = min(173, max(105, 545 - step * len(rows)))
    # Reserve a rectangle in the bottom right corner that never touches the title or byline.
    spaces = []
    for n in range(len(rows) + 1):
        left = max([337] + [100 + width(t, HEAD, size, True) for t in rows[n:]])
        y = top + n * step + 14
        if left < 575 and y < 605:
            spaces.append((left, y, 795 - left, 790 - y))
    if not spaces:
        raise ValueError("Shorten the last lines of the cover to leave room for art.")
    pages = []
    for index, slide in enumerate(data["slides"], 1):
        for body in range(32, 26, -1):
            words = slide["title"].split()
            title_size = next(
                (
                    s
                    for s in range(80, 56, -2)
                    if "\n" not in slide["title"] and width(slide["title"], HEAD, s, True) <= 638
                ),
                68,
            )
            while title_size > 58 and max(width(w, HEAD, title_size, True) for w in words) > 638:
                title_size -= 2
            title = wrap(slide["title"], HEAD, title_size, 638)
            if len(title) > 2:
                raise ValueError(f"Shorten the title on slide {index}.")
            blocks = []
            for b in slide["blocks"]:
                if isinstance(b, str):
                    lines = wrap(b, SANS, body, 636)
                    blocks.append(("text", lines, body, len(lines) * round(1.37 * body)))
                elif "code" in b:
                    src = b["code"].expandtabs(4).rstrip("\n")
                    s = next(
                        (
                            s
                            for s in range(body - 3, 20, -1)
                            if max(width(t, CODE, s) for t in src.split("\n")) < 632
                        ),
                        None,
                    )
                    if not s:
                        raise ValueError(f"Shorten the code lines on slide {index}.")
                    lines = tokens(b["language"], src, bool(index % 2))
                    blocks.append(("code", lines, s, len(lines) * round(1.31 * s)))
                elif "image" in b:
                    blocks.append(("image", b, None, b.get("height", 240)))
                elif "list" in b:
                    # An ordered list shows "1.", "2." and so on. Other lists show bullets.
                    first = b.get("start", 1)
                    numbers = (
                        [f"{first + n}." for n in range(len(b["list"]))]
                        if b.get("ordered")
                        else None
                    )
                    # Wrapped lines start under the text of the item, not under its mark.
                    room = 636 - list_indent(body, numbers)
                    items = [wrap(t, SANS, body, room) for t in b["list"]]
                    height = sum(len(i) for i in items) * round(1.37 * body)
                    height += list_gap(body) * (len(items) - 1)
                    blocks.append(("list", (items, numbers), body, height))
                else:
                    rows = b["table"]
                    s = next(
                        (
                            s
                            for s in range(body - 4, 19, -1)
                            if all(
                                width(t, SANS, s, not i) < 640 / len(row) - 22
                                for i, row in enumerate(rows)
                                for t in row
                            )
                        ),
                        None,
                    )
                    if not s:
                        raise ValueError(f"Shorten table cells on slide {index}.")
                    blocks.append(("table", rows, s, len(rows) * (s + 24)))
            start = 112 + len(title) * round(1.14 * title_size) + 23
            gap = round(body * 0.84)
            total = sum(b[-1] for b in blocks) + gap * (len(blocks) - 1)
            if start + total <= 686:
                pages.append(
                    (title, title_size, blocks, start + min(51, (686 - start - total) * 0.36), gap)
                )
                break
        else:
            raise ValueError(f"Slide {index} has too much content. Split it before review.")
    return (size, top, step, spaces), pages


def style(run, family, size, bold, color, spacing=0, italic=False):
    run.font.name = family
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic
    run.font.color.rgb = RGBColor.from_string(color)
    if spacing:
        run._r.get_or_add_rPr().set("spc", str(round(spacing * 100)))


def textbox(
    slide, name, lines, x, y, w, family, size, color, step, center=False, spacing=0, extra=0
):
    shape = slide.shapes.add_textbox(Pt(x), Pt(y), Pt(w), Pt(step * len(lines) + extra + 5))
    shape.name = name
    tf = shape.text_frame
    tf.auto_size = MSO_AUTO_SIZE.NONE
    tf.word_wrap = False
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
    tf.vertical_anchor = MSO_ANCHOR.TOP
    for i, line in enumerate(lines):
        p = tf.add_paragraph() if i else tf.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER if center else PP_ALIGN.LEFT
        p.line_spacing = Pt(step)
        p.space_before = p.space_after = Pt(0)
        p.font.size = Pt(size)
        p.font.name = family
        for text, bold, ink, *italic in line:
            run = p.add_run()
            run.text = text
            style(run, family, size, bold, ink or color, spacing, any(italic))
    return shape


def list_indent(size, numbers=None):
    """Distance from the left edge of a list to the text of its items, in points.

    A bullet needs a fixed space. A numbered list needs room for its widest number, in bold.
    """
    if not numbers:
        return round(size * 0.85)
    return round(max(width(n, SANS, size, True) for n in numbers) + size * 0.4)


def list_gap(size):
    """Extra space between two list items, in points."""
    return round(size * 0.45)


def bullets(slide, items, numbers, y, size, color, height):
    """Draw a list with a hanging indent.

    Each wrapped line is its own paragraph, as in the other text boxes. Only the first line
    of an item gets a mark. A bullet list uses real PowerPoint bullets. An ordered list
    writes each number as bold text, followed by a tab that ends where the item text starts.
    This keeps the numbers the same in PowerPoint, LibreOffice and the PDF.
    """
    if numbers:
        items = [
            [[(number + "\t", True, None)] + item[0]] + item[1:]
            for number, item in zip(numbers, items)
        ]
    lines = [line for item in items for line in item]
    step = round(1.37 * size)
    shape = textbox(
        slide, "list", lines, 81, y, 652, SANS, size, color, step, extra=height - step * len(lines)
    )
    firsts, n = set(), 0
    for item in items:
        firsts.add(n)
        n += len(item)
    indent = Pt(list_indent(size, numbers))
    for n, p in enumerate(shape.text_frame.paragraphs):
        props = p._p.get_or_add_pPr()
        props.set("marL", str(indent))
        props.set("indent", str(-indent if n in firsts else 0))
        if n in firsts and n:
            p.space_before = Pt(list_gap(size))
        if numbers:
            marks = [props.makeelement(qn("a:buNone"), {})]
            stops = props.makeelement(qn("a:tabLst"), {})
            stops.append(stops.makeelement(qn("a:tab"), {"pos": str(indent), "algn": "l"}))
            props.insert_element_before(stops, "a:defRPr", "a:extLst")
        elif n in firsts:
            marks = [
                props.makeelement(qn("a:buFont"), {"typeface": SANS}),
                props.makeelement(qn("a:buChar"), {"char": "•"}),
            ]
        else:
            marks = [props.makeelement(qn("a:buNone"), {})]
        # The file format needs the bullet settings after the spacing and before the font.
        for mark in marks:
            props.insert_element_before(mark, "a:tabLst", "a:defRPr", "a:extLst")


def label(slide, name, text, x, y, w, size, ink, bold=True, spacing=0, center=False):
    textbox(
        slide,
        name,
        [[(text, bold, None)]],
        x,
        y,
        w,
        SANS,
        size,
        ink,
        round(size * 1.35),
        center,
        spacing,
    )


def edges(cell, left, right):
    """Set all four borders of a table cell. A side with no color gets no line."""
    props = cell._tc.get_or_add_tcPr()
    for side in "LRTB":
        for old in props.findall(qn("a:ln" + side)):
            props.remove(old)
    # The file format needs the borders first, in this order, before the cell fill.
    for at, (side, color) in enumerate((("L", left), ("R", right), ("T", None), ("B", None))):
        thickness = Pt(TABLE_RULE_WIDTH) if color else 0
        line = props.makeelement(qn("a:ln" + side), {"w": str(thickness)})
        if color:
            line.set("cap", "flat")
            fill = line.makeelement(qn("a:solidFill"), {})
            fill.append(fill.makeelement(qn("a:srgbClr"), {"val": color}))
            line.append(fill)
        else:
            line.append(line.makeelement(qn("a:noFill"), {}))
        props.insert(at, line)


def table(slide, rows, size, y, h, dark):
    """Draw a table with the colors of Daniel's Canva posts.

    The header and every second body row get a shaded fill. The other rows get a plain
    solid fill. One thin line separates the columns. There are no other borders.
    """
    shape = slide.shapes.add_table(len(rows), len(rows[0]), Pt(81), Pt(y), Pt(648), Pt(h))
    shape.name = "Comparison"
    grid = shape.table
    grid.first_row = grid.horz_banding = False
    shaded, plain, rule = TABLE_DARK if dark else TABLE_LIGHT
    last = len(rows[0]) - 1
    for i, row in enumerate(rows):
        for j, value in enumerate(row):
            cell = grid.cell(i, j)
            cell.margin_top = cell.margin_bottom = Pt(1)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            edges(cell, rule if j else None, rule if j < last else None)
            cell.fill.solid()
            cell.fill.fore_color.rgb = RGBColor.from_string(plain if i % 2 else shaded)
            p = cell.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.CENTER
            p.space_before = p.space_after = Pt(0)
            run = p.add_run()
            run.text = value
            style(run, SANS, size, not i, WHITE if dark else DARK)


def picture(slide, path, record, alt, spaces, ink, cover=False):
    with Image.open(path) as pic:
        iw, ih = pic.size
    credit = record.get("credit", "")
    reserve = 25 if credit else 0

    def scale(box):
        return min(box[2] / iw, (box[3] - reserve) / ih)

    box = max(spaces, key=scale)
    x, y, w, h = box
    pw, ph = iw * scale(box), ih * scale(box)
    px = x + (w - pw) * (1 if cover else 0.5)
    py = y + (h - ph - reserve) * (1 if cover else 0.5)
    shape = slide.shapes.add_picture(str(path), Pt(px), Pt(py), Pt(pw), Pt(ph))
    shape.name = path.stem
    shape._element.nvPicPr.cNvPr.set("descr", alt)
    if credit:
        if width(credit, SANS, 16) > w - 5:
            raise ValueError(
                f"The required credit for {path.name} does not fit. Choose a different image."
            )
        label(slide, "Credit", credit, x, y + h - 23, w, 16, ink, False, center=True)


def compose(data, layout, root, cover, choice, records):
    deck = Presentation()
    deck.slide_width = deck.slide_height = Pt(810)
    deck.core_properties.author = AUTHOR
    deck.core_properties.title = " ".join(data["cover"]["title"] + data["cover"]["accent"])

    def page(bg, notes):
        slide = deck.slides.add_slide(deck.slide_layouts[6])
        background = slide.shapes.add_picture(
            str(ASSETS / "backgrounds" / (bg + ".png")), 0, 0, Pt(810), Pt(810)
        )
        background.name = "Template"
        slide.notes_slide.notes_text_frame.text = notes
        return slide

    (size, y, step, spaces), pages = layout
    c = data["cover"]
    scene = c["concepts"][choice - 1]
    slide = page("cover", scene + "\n" + str(records[cover]))
    label(slide, "Website", FOOTER, 81, 45, 500, 18, DARK, False, 3.3)
    lines = [[(t, True, DARK)] for t in c["title"]] + [[(t, True, BLUE)] for t in c["accent"]]
    textbox(slide, "Headline", lines, 81, y, 660, HEAD, size, DARK, step)
    label(slide, "Byline", "BY " + AUTHOR, 81, 703, 254, 21, DARK, spacing=0.85)
    picture(
        slide, root / cover, records[cover], records[cover].get("alt", scene), spaces, DARK, True
    )
    for i, (title, ts, blocks, start, gap) in enumerate(pages, 1):
        dark = i % 2
        ink = WHITE if dark else DARK
        notes = ["Sources", *data["sources"]] + [
            str(records[b["image"]]) for k, b, _, _ in blocks if k == "image"
        ]
        slide = page("dark" if dark else "light", "\n".join(notes))
        label(slide, "Page", f"{i:02}", 698, 44, 51, 26, ink)
        label(slide, "Website", FOOTER, 81, 706, 410, 22, ink, spacing=0.8)
        textbox(slide, "Heading", title, 81, 96, 651, HEAD, ts, BLUE, round(1.14 * ts))
        y = start
        for k, b, s, h in blocks:
            if k == "table":
                table(slide, b, s, y, h, dark)
            elif k == "image":
                picture(
                    slide, root / b["image"], records[b["image"]], b["alt"], [(81, y, 648, h)], ink
                )
            elif k == "list":
                bullets(slide, *b, y, s, ink, h)
            else:
                textbox(slide, k, b, 81, y, 652, CODE if k == "code" else SANS, s, ink, h / len(b))
            y += h + gap
    dark = len(pages) % 2 == 0
    ink = WHITE if dark else DARK
    slide = page("end-dark" if dark else "end-light", "")
    lines = [[(line, True, BLUE if i == 0 else ink)] for i, line in enumerate(CLOSING)]
    textbox(slide, "Closing", lines, 65, 182, 680, HEAD, 80, ink, 94, True)
    label(slide, "Author", AUTHOR, 80, 584, 650, 22, ink, spacing=1, center=True)
    return deck
