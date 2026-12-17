# Report and reply format

## Classification

Start the report with this block, once:

```markdown
PR type: <task type from the repository's guidance, or a short description of the change>
Scope: <the area, feature, or files the PR covers>
Guidance used: <the repository guidance files that apply, or "none found">
Worktree: <absolute worktree path>, on branch <head branch>
```

Then add one section per unresolved thread, using the templates below. Every section ends with the reply that was posted, or will be posted after approval.

If there are no unresolved, non-outdated threads, say so in one sentence instead.

## Fix

```markdown
### <short description of the comment>
Comment: <permalink>
Verdict: Fix

Why: <why the reviewer is right, with the code and guidance that show it>

Fix:
- `<path>`: <the change>
- Checks: <tests, lint, and other checks to run>
- Commit: <commit URL, once pushed>

Reply:
> 🤖 Fixed in <commit URL>. <what changed and where>
```

When several threads share one fix, write the plan once in a `## Shared fix: <short name>` section before the thread sections. Each thread's `Fix:` line then points to it, and each reply links the same commit.

When you fix only part of the comment, say what you changed and why the rest stays:

```markdown
> 🤖 <what stays, and why, with evidence>. <what you changed instead> in <commit URL>.
```

## Reply

```markdown
### <short description of the comment>
Comment: <permalink>
Verdict: Reply

Why: <why the comment is wrong or already handled>

Reply:
> 🤖 <short reply with concrete evidence>
```

When a commit already on the branch made the change, link it: `🤖 Already done in <commit URL>. <where the change is>`.

## Needs clarification

```markdown
### <short description of the comment>
Comment: <permalink>
Verdict: Needs clarification

Missing evidence: <what the PR, code, and guidance can't settle>

Reply:
> 🤖 <one focused question that settles it>
```

## Not raised by reviewers

If you noticed a problem that no thread raised, list it in one line at the end of the report, under this heading. Don't plan a fix or write a reply for it. The user decides whether it is worth a change.

## Before I apply anything

End the report with this section when you are waiting for approval. List any question that isn't tied to one thread, such as a check that already fails at the PR head. Then say what you will do once the user approves.

## Reply tone

Start every reply with `🤖 `, whoever wrote the comment. Readers can then tell an agent wrote it.

Match the rest of the tone to the author of the thread's first comment:

- **AI review bot.** The body contains a marker such as `<!-- START_LLM_REVIEW -->`, starts with 🤖, or comes from an LLM review bot such as GitHub Copilot, CodeRabbit, Cursor Bugbot, or an in-house review bot. Skip thanks, apologies, compliments, and hedging. Open with the verdict, then give the evidence. Be blunt but accurate, and never sarcastic or dismissive.
- **Person.** Keep the reply short and polite.

Linter bots such as reviewdog report tool output, not AI review. Use the tone for a person with them.
