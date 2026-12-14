# Writing for Daniel's readers

Write for developers who know the basics but may be new to this technique. Use short, concrete English. Open with a problem the reader can recognize. Give each slide one job. Prefer a specific outcome such as “Why a cancelled request still holds a database connection” over a broad subject label.

Choose the structure that fits:

- Walkthrough: show the symptom, explain the cause, show the smallest useful fix, then verify it.
- Comparison: define each option, compare them on the same example and units, then show when to choose each.
- Concept: use a concrete example, explain the mechanism, then test the reader's intuition with an edge case.
- List: use one slide per item. Explain the problem each item solves and one reason to choose it.

Aim for 8–12 pages including the cover and closing page. Use fewer when the lesson is complete. Keep body slides near 25–50 words, fewer with visuals. Bold only key phrases. Keep the same example and identifiers throughout. Give a practical takeaway before the closing page. Avoid generic introductions, invented personal stories, unsourced performance numbers and exaggerated promises.

Check current facts and APIs in official documentation, specifications, release notes or original papers. Record source URLs in the draft. Show the sources in the review and keep them in speaker notes. Distinguish measured results from hypothetical numbers. Never claim to have run a test you did not run.

Use code when it teaches the point. Keep snippets short, typically 4–10 lines. Give the language and version when relevant. Test the displayed logic in an isolated example with the same inputs, including the failure case. Write these tests in `repo/`, which becomes the example repository of the post. See [the repository guide](repository.md). For Go use gofmt and go test. For Rust use rustfmt and rustc --test or cargo test. Inspect compiler output for intentional failures. Mark omissions or pseudocode clearly. For SQL use a disposable database when available. Never run example migrations on an existing database. Use a diagram, comparison or worked example for concepts that need no code.

## Post introduction

Write the introduction after the slides are final. Daniel pastes it above the carousel on LinkedIn, so it must make a reader open the slides. Keep it out of the slides, content.json and the review ID. It needs no separate approval, but Daniel may ask for changes.

Use this shape:

1. **A bold headline on one line.** Make it a hook, not a label: a problem the reader has, a surprising claim, or news. It may differ from the cover headline. An exclamation mark is fine. LinkedIn has no bold formatting, so run `python3 <skill-dir>/scripts/bold_text.py "The headline"` and use its output.
2. **A blank line, then two short paragraphs.** The first names the problem or the context in terms the reader recognizes. The second says what the post shows and why it is worth reading. Use one to three sentences each, 40–70 words in total.
3. **A blank line, then the repository link on its own line:** `Code: https://github.com/danielmesquitta/<name>`. Add it only after the repository is public and its checks pass. It does not count toward the word limit. Leave it out if the draft skips the repository.

Write in the first person, in Daniel's voice, as plain text. Use no hashtags, emojis or lists, and no link except the repository link, unless Daniel asks. Every claim must match the slides and their sources. The rules above still apply: no invented personal stories, unsourced numbers or exaggerated promises.
