---
name: pr-description
description: >-
  Must always apply when writing or changing a pull request (PR) description. Keeps it short and
  useful, and follows the repository's PR template. Applies when opening a PR, running
  `gh pr create` or `gh pr edit --body`, updating the text after new commits, or shortening it.
  Also applies when linking PRs that depend on each other or stating their merge order, and keeps
  the dependency lines in both PRs in sync.
  Use it even when the user only says "open a PR" or "push this and create the PR", and when
  another skill opens the PR. If the repository has its own pr-description skill, read both,
  because this one holds the user's own rules. Not for commit messages, review replies, or PR
  comments.
---

# PR description

Help a reviewer understand the change in about two minutes. Read the `plain-english` skill and
follow it for all the text.

## Use the repository's own skill too

Some repositories have their own `pr-description` skill or something related, in `.agents/skills/`, `.cursor/skills/`
or `.claude/skills/`. If the target repo has one, read it as well. It decides the sections and
the content that repo requires. This skill still decides the length, the plain language and the
checks before you post.

## 1. Find the template

Look in the target repo, on the base branch: `.github/`, the root, then `docs/`. File names
ignore case. Skip templates inside submodules or vendored folders, because they belong to other
repos.

- **One template:** use it.
- **Several** (`.github/PULL_REQUEST_TEMPLATE/`): pick the one that fits the change. The default
  template often says which one to pick.
- **None:** use `Summary`, `Requested Feedback` (only if you have questions), `Testing`,
  `Dependencies` and `Risks` (each only if there are any).

Keep the template's headings, their order and its fixed text. Keep every checklist item word for
word, even the ones you leave empty, because reviewers and scripts look for them. Replace only the
hints and comments with real text, and leave no empty placeholder such as `cc: @`. Tick a box only
when it is true. Delete a section only if the template says you can. Otherwise write "None" or
"Not applicable", with a short reason if it is not obvious.

Dependencies and risks always get their own headings, even when the template has none for them. Use
the template's heading if it has one. Otherwise add `Dependencies` and then `Risks` after the
template's last section, at the same level as its headings. Do not add a heading that would have
nothing under it.

If another skill asks for other sections, put that content under the closest template heading.

## 2. Collect the facts

Read the full diff against the base branch, not only the last commit. Read the ticket too. Use
only results you saw. Never write that a check passed if you did not run it or see its result.

Then ask who uses the changed code, and what they will notice after the merge. Look for a changed
default, error, limit, metric, log or config, and for code that depended on the old behavior. The
diff rarely says this, so it is often the most useful part of the description.

If you cannot find why the change is needed, ask the user. A guessed reason looks like a fact to
the reviewer.

Then find the dependencies, in both directions: what must happen before this PR, and which PRs
wait for it. Look at:

- the ticket's links, such as "is blocked by" and "blocks", and its sibling tickets
- the base branch, if this PR is stacked on another PR
- PRs that mention this PR or its ticket
- code, config, schema or access that must be live before this change works

Check the live state of each PR you find. List only work that must happen in a certain order.
Related work is not a dependency. If the order is not clear, ask the user.

## 3. Write it

Put these under the headings from section 1, and skip the ones that do not apply:

- **What changes and why**, in the first two sentences. Link the ticket.
- **What changes for the people who use this code**, and what they must do, if anything.
- **What a reviewer could not guess from the diff**, such as a decision, a limit or a known gap.
- **What the PR does not do**, if a reader could expect it. For example, "sends no traffic yet".
- **Dependencies**, under their own heading. Say what must happen before this PR, and which PRs
  wait for it. See below.
- **Risks**, under their own heading. Say what can break, and whether the PR is safe to revert.
- **Questions you need answered**, numbered, with one decision each.
- **Testing.** Say what you checked and the result. Also say what you did not test.

Explain a project name in a few words the first time. Use a table only to compare cases.

### How to write dependencies

Write one or both of these lists:

- **Depends on:** what must happen before this PR can merge.
- **Required by:** the PRs that must wait for this one.

For each item:

- **Link the PR.** Link the Jira ticket only when the work has no PR yet, and say what work must
  be done and who does it, if you know. Do not list both for the same work.
- **Say what it provides**, in a few words.
- **Give the exact condition**, such as merged, deployed, or flag turned on. "Merged" is not
  enough when the change must also be live.
- **Say what breaks in the wrong order**, if it is not obvious.

Number the `Depends on` items in the order they must happen. If the order does not matter, say so
and use bullets.

## 4. Cut it

Match the length to the change. A small fix needs a few sentences. A large PR should stay under
about 500 words, not counting the template's own text. Remove:

- lists of files or commits, and the history of how the PR changed
- a step-by-step retelling of the code
- long evidence, such as full test lists, logs and matrices. Give the result in one line and link
  the rest.
- problems you checked and ruled out
- facts written twice

Never cut a risk, a known gap, a changed behavior, a dependency, the merge order, a deploy step or
an open question to save words. Those are what the reviewer needs most.

## 5. Update an existing description

Read the live text first. Keep what other people wrote, plus images, links and ticked boxes.
Rewrite the text to describe the PR as it is now, and correct any line that new commits made
false. Do not add an "Update" section, because reviewers read the description once, not as a log.

### Keep both sides in sync

A dependency between two PRs must appear in both descriptions. If this PR lists another PR under
`Required by`, that PR needs a matching `Depends on` item, and the reverse. Do this for new PRs
too, once the new PR has a number to link.

1. Read the live description of the other PR. Change only its dependency lines.
2. Update both sides when a dependency is added, removed or replaced. When work that had only a
   Jira ticket gets a PR, replace the ticket link with the PR link.
3. Tell the user which PRs you changed, and which ones you could not change.

If the user asked you to post or update this PR's description, that also covers the dependency
lines in the user's own related PRs. If someone else owns the other PR, show the user the text and
ask first. If the user asked only for a draft, post nothing and show the text for both sides.

## 6. Check before you post

- Does every template heading remain?
- Do dependencies and risks have their own headings, if there are any?
- Can a reviewer from another team follow it?
- Is every number and claim backed by something you saw?
- Are the dependencies in the right order, each with a link and an exact condition?
- Do both PRs in each dependency say the same thing?
- Are there no tokens, personal data or signed URLs?

Pass the text with `--body-file`, so the shell does not change backticks or `$`. Then read the
live text back. This skill does not give permission to post, except for the matching dependency
lines described in section 5. Follow the user's rules on GitHub writes.

## Example

A large PR in a repo whose template has `Summary`, `Requested Feedback` and `Testing`:

```markdown
## Summary

This PR moves invoice export from the old billing app to `invoice-service`
([BILL-210](https://example.com/BILL-210)). The old app times out on accounts with more than
10,000 invoices.

The new export returns the same CSV columns in the same order. It reads from the replica
database, so an invoice can take up to a minute to appear.

This PR does not send any traffic to the new export. The `new_invoice_export` flag is off.

### Known differences

| Case                     | Old app       | `invoice-service`         |
| :----------------------- | :------------ | :------------------------ |
| Account with no invoices | Empty file    | File with only the header |
| Deleted customer         | Customer name | `Deleted customer`        |

## Requested Feedback

1. **Deleted customers.** Can we stop showing their names? Legal asked for this in BILL-188.
2. **Delay.** Is one minute acceptable for the finance team?

## Testing

- The new tests compare both exports for 24 accounts. Only the two cases above differ.
- The unit tests and the linter pass.
- I did not test an account with more than 50,000 invoices.

## Dependencies

**Depends on**, in this order:

1. [billing-db#88](https://example.com/billing-db/pull/88) must be merged and deployed first. It
   adds the index that the export query needs. Without it, the query times out on large accounts.
2. [BILL-205](https://example.com/BILL-205) has no PR yet. The platform team must give
   `invoice-service` read access to the replica database before this PR merges.

**Required by**

- [billing-web#412](https://example.com/billing-web/pull/412) turns on `new_invoice_export`. Merge
  it only after this PR is deployed.

## Risks

- Large exports add load to the replica database once the flag is on. I did not measure how much.
- This PR is safe to revert while the flag is off. After that, turn the flag off first.
```

The matching lines in the description of `billing-web#412`:

```markdown
## Dependencies

**Depends on**

1. [invoice-service#57](https://example.com/invoice-service/pull/57) must be merged and deployed
   first. It adds the export that this flag turns on.
```

A small fix in the same repo, with no dependencies or risks:

```markdown
## Summary

Fixes the crash when an invoice has no due date ([BILL-231](https://example.com/BILL-231)). The
export now leaves that column empty.

## Requested Feedback

None.

## Testing

I added a test with no due date. It failed before the fix and passes now.
```
