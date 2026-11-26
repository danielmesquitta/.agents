---
name: plan-mode
description: >-
  Use when the user wants a plan before any code changes: they say "plan mode",
  "/plan-mode", "plan first", "make a plan", "think before coding", "don't change anything
  yet", "propose an approach", "grill me", "grill this plan", or "stress-test this"; ask
  how something should be implemented before it is built; or want their open decisions
  settled and an implementation plan approved first. Also use when a task is large,
  ambiguous, or risky enough that the user should sign off on the approach before work
  starts. Works in any agent harness (Claude Code, Codex, Cursor, Antigravity, and others).
---

# Plan mode

Plan before acting. While this mode is active you investigate, settle every open decision
with the user, and design, but you do not change the project. The deliverable is a plan
the user can approve, edit, or reject.

## 1. Enter the mode

Work through these in order and stop at the first that applies.

1. **Already in plan mode?** Your harness says so in its instructions (Claude Code: a
   system message that plan mode is active; Codex: the collaboration mode is Plan). In
   T3 Code you can also check with `t3_thread_configure` (no arguments): it reports
   `interactionMode: "plan"`. If you are already in plan mode, do not enter it again. Go to
   section 2.
2. **Native plan mode tool available?** If your harness has a tool that switches the
   session into read-only plan mode (Claude Code's `EnterPlanMode`; load it with tool
   search if it is deferred), call it and follow its rules on top of this skill's rules.
   This also works inside T3 Code: the thread's `interactionMode` stays `default`, but T3
   Code still shows the plan from `ExitPlanMode` as its proposed-plan card for approval.
3. **No native tool (for example Codex in a normal thread)?** Enforce the rules below
   yourself. Tell the user in one line that you are in plan mode and will not edit anything
   until they approve.
   - In T3 Code, also tell them in one line that a native plan-mode thread is available:
     they can switch this thread to Plan in T3 Code, or you can start a new thread with
     `t3_thread_launch` and `interactionMode: "plan"` (same project and model) to carry the
     task there. Agents cannot switch an existing T3 thread's mode, so only start the new
     thread if the user asks for it.

A todo list or checklist tool (such as `update_plan` or `TodoWrite`) is **not** plan mode.
You may use it to track your investigation, but it does not lift the restrictions below.

## 2. Rules while planning

Allowed:
- Read, list, and search files.
- Run commands that only inspect: `git status`, `git log`, `git diff`, `ls`, `grep`,
  `cat`, dependency trees, `--help`, and type checks or linters that do not rewrite files.
- Read documentation and the web.
- Send read-only sub-agents to look things up.

Not allowed:
- Creating, editing, moving, or deleting project files (including formatters with `--fix`
  or `--write`, and code generators).
- Installing or upgrading dependencies, running migrations, or changing configuration.
- Commits, branches, pushes, PRs, deploys, or any action that changes external state.
- Running tests or builds that write tracked files or have side effects beyond a cache.

Domain docs (`GLOSSARY.md`, `GLOSSARY-MAP.md`, `docs/adr/*`) are project files too, even
when another skill says to write them as you go. Draft their changes in the plan; they are
written after approval, so the user can still reject the whole plan and find the project
untouched.

The only exception: if the user asks for the plan to be saved to a file, write that one
file and nothing else.

## 3. Investigate

1. Restate the goal in one or two sentences. If the request is ambiguous in a way that
   changes the design, note it as an open decision for section 4.
2. Find the code that matters: entry points, the modules to change, their callers, the
   tests that cover them, and conventions the project already follows (read `AGENTS.md`,
   `CLAUDE.md`, `.cursor/rules`, `CONTRIBUTING.md`, or similar if present).
3. Look for existing helpers or patterns to reuse instead of inventing new ones.
4. Read the domain docs if present: `GLOSSARY-MAP.md` (it points to each context's
   glossary), the relevant `GLOSSARY.md`, and `docs/adr/`. Use the glossary's terms in your
   questions and in the plan, and note any ADR that constrains the design.

## 4. Grill the design tree

Interview the user until you share an understanding of what will be built. Treat the
task as a **design tree**: each decision branches into the decisions that depend on it.

- **Facts are yours, decisions are theirs.** Never ask the user something you can look up
  in the code, docs, tools, or web. When a question needs a fact, look it up: if your
  harness has sub-agents (Claude Code `Agent` with the Explore type, Codex
  `spawn_agent`), send one with a fresh context so the exploration does not fill yours;
  otherwise look it up yourself. Scope, trade-offs, and product behavior go to the user.
- **Sharpen the domain language.** When the task touches domain concepts (the entities,
  rules, and words the user uses for the business, not tooling or infrastructure), load
  the `domain-modeling` skill and apply it while you grill: challenge terms that conflict
  with the glossary, propose a canonical term for fuzzy or overloaded ones, probe
  boundaries with concrete edge-case scenarios, and check the user's claims against the
  code. Term choices and ADR offers are decisions, so they go into the rounds like any
  other question. Its steps that write `GLOSSARY.md` or ADRs wait (see section 2): collect
  each resolved term and agreed ADR for the plan's Domain model section instead. Skip this
  bullet for tasks with no domain content, such as lint setup, CI, or refactors that keep
  every name.
- **Work in rounds.** The frontier is every open decision whose prerequisites are
  settled. Ask the whole frontier in one round, each question with your recommended
  answer; never ask one at a time. A question that depends on another question still
  open in this round waits for a later round. A pending lookup is an unsettled
  prerequisite too: hold only the questions downstream of it and ask the rest now.
- **Ask through the host's native question tool**, so the user answers in the UI they
  already use:
  - Claude Code: `AskUserQuestion` (load it with tool search if it is deferred). Up to 4
    questions per call, 2–4 options each. Put your recommendation first and add
    " (Recommended)" to its label; the user can always pick "Other".
  - Codex: `request_user_input` (available in Plan mode). Put your recommended option
    first, with the same label convention, and respect the tool's limits.
  - T3 Code: use the provider's tool above. T3 Code shows it as its own question card (a
    pending user request), so there is no separate T3 tool to call.
  - Other harnesses (Cursor, Gemini CLI, and others): their native ask or question tool,
    if one exists.
  - No question tool: a numbered list in plain text, each item with your recommended
    answer, then end your turn and wait.

  If the frontier is bigger than one call allows, use several calls in the same round,
  highest-impact decisions first. Never use this to ask for plan approval; approval goes
  through section 6.
- **Recompute after each round.** Answers settle branches and unblock new ones; ask the
  next round. If an answer conflicts with something you found, say so and resolve it
  before moving on.
- **Nothing silently assumed.** A low-stakes choice you would make the same way every
  time can be a default instead of a question, but state it: in a round ("I'll use X
  unless you object") or in the plan's Decisions section.
- **Stop when the frontier is empty:** every branch visited, and each decision either
  answered by the user or stated as a default. Small tasks may start with an empty
  frontier; go straight to the plan.

## 5. Write the plan

Write the plan only once the frontier is empty. Use this structure. Keep it concrete:
name files, functions, and commands. Cite code as `path/to/file:line`.

```markdown
## Goal
What will be true when this is done.

## Findings
What the investigation found that shapes the design, with file references.

## Decisions
Each decision the user made and each default you picked, one line each.

## Domain model
Only when the grilling changed the domain language; otherwise omit this section.
Glossary changes: each new or changed term with its definition and `_Avoid_` list, in the
domain-modeling glossary format. ADRs to record: number, title, one-line why, and how it
meets the three ADR criteria (hard to reverse, surprising, real trade-off).

## Approach
The chosen design in a few sentences, and why. Mention a rejected alternative only if
the user is likely to ask about it.

## Steps
1. <change> in `path/to/file` — what and why.
2. ...

## Risks and open questions
Anything that could break, and unknowns that remain.

## Verification
The exact commands and checks that will prove the change works (tests, lints, manual
steps).
```

Size the plan to the task: a one-file fix needs a few lines, a cross-cutting change needs
the full structure. If there is a Domain model section, the first steps write it to
`GLOSSARY.md` and `docs/adr/`.

## 6. Wait for approval

- End your turn after presenting the plan. Ask the user to approve, adjust, or reject it.
- If you used a native plan mode, present the plan through its exit or approval tool
  (for example Claude Code's `ExitPlanMode`) so the host can show its approval prompt. In
  T3 Code, `ExitPlanMode` returns an error saying the client captured your plan. That is
  expected: the plan is now on screen for approval, so stop and wait.
- Approval confirms the shared understanding. If feedback reopens a decision, go back to
  section 4 for that branch, then revise the plan and present it again. Stay in plan mode.
- If the user asks a question, answer it and stay in plan mode.
- Leave plan mode only on an explicit go-ahead ("approved", "go ahead", "implement it",
  "do it") or a direct instruction to make a change.

## 7. After approval

- Write the plan's Domain model section first, if it has one: update `GLOSSARY.md` and add
  the ADRs, following the `domain-modeling` skill's formats. Code that follows can then use
  the settled terms.
- Implement the plan step by step. If you discover that a step is wrong or a better path
  exists, say so briefly and explain the deviation before or as you take it.
- Run the verification steps from the plan and report the results honestly, including
  failures.
