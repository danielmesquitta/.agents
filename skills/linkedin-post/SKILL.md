---
name: linkedin-post
description: Plan and build Daniel Mesquita's square engineering carousel posts. Use for carousel ideas, drafts, revisions, and approved PDF and editable PowerPoint posts about software engineering, computer science, system design, Go or Rust. Each post also gets a public GitHub repository with runnable examples and a README. Use for requests to match Daniel's carousel template, not general programming questions.
---

# LinkedIn Post

Keep the conversation in the user's language. Write the post in English unless asked otherwise. Use the plain-english skill for English copy. Read the current conversation first. Resume the last step the user reached, including any choices already made.

## 1. Choose one topic

- No topic? Suggest exactly 50 distinct, numbered ideas. Group them by software engineering, computer science, system design, Go, and Rust, ten each. Number continuously from 1 to 50.
- A broad area such as “Rust”, “Go”, or “distributed systems”? Give 50 ideas **within that area**. Divide them into five useful subtopics. Respect any narrower constraints.
- Give each idea a short headline and a specific lesson. Vary the problem, technique, and example. Remove duplicates across groups. Check the count. Wait for a number or topic. A numbered choice refers to the latest list.
- A concrete subject such as “Rust's borrow checker”, “consistent hashing”, or “Go context cancellation” is enough. Skip the list, even if the user has no headline yet. If the user asks only for ideas, stop after the ideas.

## 2. Draft the entire post and propose the artwork

Read [the writing guide](references/writing.md), [the template and input format](references/template.md) and [the repository guide](references/repository.md). Work in a fresh, descriptive folder in the requested output directory or the current workspace. Keep related files together. Never overwrite an unrelated post.

Research the topic. Verify technical claims against authoritative sources, test runnable code, and disclose any untested parts. Give every code block its real language so the builder can color it. Save the draft as content.json. It is fine to draft in chat if file tools are unavailable. Do not fetch artwork, make images, render slides or export files yet.

Plan the example repository now. Write the tested code in `repo/` inside the post folder, in the layout of the repository guide, and make `make check` pass. All code must compile and run. Keep an error only when the error is the lesson, and mark it as the guide says. Record the plan under `repository` in content.json. Do not run `git init` or contact GitHub yet, except to check that the name is free.

Run `python3 <skill-dir>/scripts/build_post.py content.json` to check the draft and get its review ID. Show the user the actual draft in chat, including:

1. The exact cover headline, every numbered slide's text and code, any table data, and the closing copy. Explain which visuals would appear where and why. Show sources and relevant test results separately from the post.
2. **Five distinct numbered cover concepts in words only.** For each, describe the main scene, how it explains the topic, and which smaller drawings will fill the open areas around the headline. Follow the [cover composition guide](references/artwork.md) when planning all five options. Offer different ideas, not five color changes. A suitable web image, a diagram or a fresh illustration can all work. Recommend one and explain why.
3. **The example repository.** Show its name and full URL, its description, each example with its slide, each intentional error, and the result of `make check`. Say plainly that approval of the draft also approves this public repository.
4. Ask the user to approve or edit the draft and choose one cover. They can combine options or request new ones. Let them answer both in one reply.

**Stop here.** Require both approval of this draft and an explicit cover choice. “I like 3” selects the cover only. “Draft approved” approves the copy and the repository plan, not a cover. Ask only for what is missing. Never infer either choice from silence, a recommendation, or approval to install this skill. Do not treat an idea number as a cover number.

Keep a valid choice when the other part changes. After a text, code, interior visual or repository plan change, present the changes and get approval for the revision. For a new cover round, preserve approved copy and wait for a new choice. Record a user-specified combination as the selected concept, replacing one option. If the combination is clear, their request counts as the choice. Recheck the final draft. A new topic resets both decisions.

## 3. Obtain the chosen artwork

Only after both decisions, create or source **only the selected cover** and the planned interior visuals. Use the image generation tool for original illustrations, or search for existing images when useful. Fill the cover with a main illustration and smaller drawings from the same scene. Follow [the artwork guide](references/artwork.md). Never render code, article text, or the headline into an illustration. Use legible diagrams, screenshots, images or tables on interior pages when they teach something. No image quota.

## 4. Build and check

From the post directory run the command below. Substitute the real script path, current review ID and chosen number. The arguments record user decisions. They do not grant permission.

```sh
python3 <skill-dir>/scripts/build_post.py content.json --approved-draft REVIEW_ID --cover NUMBER
```

The builder first checks that `repo/` has its README, license, Makefile and CI workflow. Then it creates an editable PPTX and exports that same deck to PDF. It also runs checks and renders previews. Inspect every preview at phone size and at full resolution. Compare with the approved draft. Check the cover at phone size. If a large area still looks empty, add or reposition a supporting drawing. Keep the headline, website, byline and main action easy to see. Fix clipping, alignment, tiny code, overlapping art, low contrast, and inaccurate diagrams. Check the syntax colors of every code block against the code section of the template guide. Rebuild and inspect after fixes. If a fix requires a content change, get approval for that change first. Never silently substitute a different concept.

## 5. Publish the example repository

When the slides pass the checks, publish `repo/` as the guide's section “Publish” says. The approved draft is the permission for this one public repository, so do not ask again. Make sure the code on the slides and the code in `repo/` still match. Run `make check`, create the repository under `danielmesquitta`, and push. Then run `make check` in a fresh clone and confirm that the first CI run passed. If the draft says to skip the repository, skip this step.

## 6. Write the post introduction and deliver

When the repository is published, write the post introduction. This is the text Daniel pastes above the carousel on LinkedIn. It never appears on a slide. Follow the introduction section of [the writing guide](references/writing.md). It ends with the link to the repository. Save it as intro.txt beside content.json.

Deliver links to both files and to the repository, and show the introduction in a code block, ready to copy. Report the result of the fresh clone and of CI. Flag any remaining limitation. Keep source files available for revision. Do not post to LinkedIn. The repository is the only thing this skill publishes online.

For revisions, preserve unchanged approved content and choices. Make a copy before replacing a delivered version. If a revision changes what the post teaches, update the introduction to match. If a revision changes code, change `repo/` to match, run `make check` and push a new commit. Never delete a repository or force-push.
