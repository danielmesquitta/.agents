# Template and input format

Use the installed skill directory in place of <skill-dir>. Run the builder from the post folder. The system Python launcher finds the Codex Python runtime or a Python with Pillow and python-pptx. PDF export needs LibreOffice, Poppler and fontconfig. Code highlighting needs Node.js 20 or later. The project uses bundled fonts during export. Install the supplied TTFs on another computer to edit with matching fonts.

## Draft

Use UTF-8 JSON. The following fragment shows the shape. Replace every example value with reviewed content. Use as many slides as the topic needs.

```json
{
  "slug": "bounded-queues",
  "cover": {
    "title": ["WHEN A QUEUE"],
    "accent": ["FILLS UP"],
    "concepts": [
      "A full inbox spills messages to show that arrivals exceed capacity. Place it at bottom right.",
      "A worker signals a delivery driver to wait beside a loaded cart on the right. This shows backpressure.",
      "A ticket dispenser runs out of tickets below the headline. Each ticket represents one slot.",
      "A conveyor belt stops at a full bin on the right. The stopped belt represents the producer.",
      "A diagram below the title shows three occupied slots and a fourth message waiting outside."
    ]
  },
  "slides": [
    {"title": "A slow consumer", "blocks": [
      "A buffered channel can hold **two values** here.",
      {"language": "go", "code": "jobs := make(chan int, 2)\njobs <- 1\njobs <- 2"},
      "A third send waits until a receiver frees a slot."
    ]},
    {"title": "The next send", "blocks": [
      {"image": "assets/queue.png", "alt": "Two full slots and a third item waiting to enter.", "height": 236},
      "The sender waits while the buffer is full."
    ]},
    {"title": "Count the slots", "blocks": [
      {"table": [["Action", "In queue"], ["Send twice", "2"], ["Receive once", "1"]]},
      "Receiving a value frees a slot."
    ]},
    {"title": "Two ways to cope", "blocks": [
      {"list": ["**Wait.** Block the sender until a slot is free.", "**Drop.** Reject the new value."]}
    ]}
  ],
  "sources": ["https://go.dev/ref/spec#Send_statements"],
  "repository": {
    "name": "bounded-queues",
    "description": "Runnable Go examples of a bounded queue: a full buffer, a waiting sender and a dropped value.",
    "examples": [
      "examples/01-full-buffer: a third send waits (slides 01–03)",
      "examples/02-drop: reject the new value instead of waiting (slide 04)",
      "_does_not_compile/send-on-receive-only: the compiler rejects the send (slide 05)"
    ]
  }
}
```

The `repository` object plans the public example repository. See [the repository guide](repository.md). The name becomes `https://github.com/danielmesquitta/<name>`: lowercase letters, digits and hyphens, normally the slug. The description is one sentence of at most 350 characters. List each example with the slide it belongs to, including each intentional error. If no useful example exists, write `"repository": {"skip": "<reason>"}` instead and explain it in the review. The review ID covers this object, so a change to the plan needs a new approval.

Use simple strings for paragraphs with optional **bold**. Use the list, code, image and table objects above in reading order. A list has one string for each item, with optional **bold**. It is a bullet list by default. Use it for parallel items, such as options, not for normal prose. Add `"ordered": true` for a numbered list, and use that when the order matters, such as steps. The builder always makes the numbers bold: `{"list": ["Read the value.", "Write the value."], "ordered": true}`. To show code for one item, end the list after that item, add the code block, then start a new list. A numbered list that continues after such a break takes `"start"` with its first number, for example `"start": 3`. Tables use a header row and short cells. Height is in points. Keep cover lines short. Use 2–5 lines total and place the emphasized ending in accent. Titles wrap automatically. Use a newline to force a heading break. Keep code under 40 characters per line where possible. Split dense slides or shorten the draft before review.

## Code

Every code block needs its real language, for example go, rust, sql, bash, json, yaml, toml, python, typescript, c, cpp, java, docker, proto or diff. The builder lists all supported names when it rejects one. Use text only for content with no syntax, such as program output or a log line. Never use text to avoid a highlighting problem.

The builder colors code with the same grammars and themes as VS Code. It needs no setup. Dark slides use the Dark+ theme. Light slides use the One Light theme. Brackets get a different color for each nesting level. Daniel's original posts use these same colors, so do not pick colors by hand and do not paste code as an image.

The highlighter reads code without compiling it, so a fragment such as a single statement still gets colors. It colors a name by its position. For the best result:

- Write code a compiler would accept. A syntax error, such as a string with no closing quote, can give the rest of the block the wrong color.
- Keep enough context to show what a name is. `var light Light` colors `Light` as a type. A bare `Light` on its own line is colored as a variable.
- Put one language in each block. Split a block that mixes a shell command with its output.

After each build, check the code on every preview:

- Keywords, types, function names, strings, numbers and comments each have their own color.
- No block is a single color, unless its language is text.
- A comment is one color from start to end. A string is one color from quote to quote.

The builder prints a note for each block that has only one color. If a block fails this check, fix the language name or the code, then rebuild. A code change needs the user's approval, the same as any other content change.

## Layout

The page measures 810 × 810 points, equivalent to 1080 × 1080 pixels at 96 dpi. The background files contain the original waves, rules, arrows and closing icons from Daniel's PDFs. The cover has no arrow. Its picture sits in the bottom right corner, and the headline sits low on the page, close to the picture. Cover text, byline, slide numbers, headings, paragraphs, code, tables and closing copy remain editable. The first content slide is dark. Following pages alternate light and dark, including the ending. Leave margins near 81 points. Use Antonio Bold for headings, Open Sans for prose, and Fira Code for code. Code colors come from the highlighter. The blue accent is #37B5FF. Preserve Daniel Mesquita and DANIELMESQUITTA.COM exactly.

Tables use the colors of Daniel's Canva posts. The builder sets them, so do not pick table colors by hand. Every row has a solid fill, so the background waves never show through a table. The header row and every second body row are shaded: #F1F1F1 on light slides and #342F2F on dark slides. The other rows are plain: #FFFFFF on light slides and #2B2526 on dark slides. One thin, soft line separates the columns: #D5D5D5 on light slides and #252020 on dark slides. Daniel asked for this soft line, so do not use the dark line of the older Canva posts. There are no other borders and no blue header. After each build, check that every table matches this.

The static fonts come from Google Fonts (ofl/antonio, ofl/opensans and ofl/firacode). Their OFL files are next to the fonts. The template needs no access to Downloads.

The file scripts/highlight.mjs is a bundle of Shiki 4.6.1 with its VS Code grammars and themes. Its licenses are in scripts/highlight-LICENSES.txt. Its source is scripts/highlight.src.mjs, which also explains how to rebuild it.
