---
name: plan-mode
description: >-
  Enter a read-only planning mode: investigate the codebase, ask only the questions that
  block a decision, write a concrete implementation plan, and stop for approval before
  changing anything. Use this whenever the user says "plan mode", "/plan-mode", "plan
  first", "make a plan", "think before coding", "don't change anything yet", "propose an
  approach", or asks how something should be implemented before it is built. Works in any
  agent harness (Claude Code, Codex, Cursor, Antigravity, and others): it uses the host's
  native plan mode when one exists and enforces the same rules itself when none does.
---

# Plan mode

Plan before acting. While this mode is active you investigate and design, but you do not
change the project. The deliverable is a plan the user can approve, edit, or reject.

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

Not allowed:
- Creating, editing, moving, or deleting project files (including formatters with `--fix`
  or `--write`, and code generators).
- Installing or upgrading dependencies, running migrations, or changing configuration.
- Commits, branches, pushes, PRs, deploys, or any action that changes external state.
- Running tests or builds that write tracked files or have side effects beyond a cache.

The only exception: if the user asks for the plan to be saved to a file, write that one
file and nothing else.

## 3. Investigate

1. Restate the goal in one or two sentences. If the request is ambiguous in a way that
   changes the design, note it.
2. Find the code that matters: entry points, the modules to change, their callers, the
   tests that cover them, and conventions the project already follows (read `AGENTS.md`,
   `CLAUDE.md`, `.cursor/rules`, `CONTRIBUTING.md`, or similar if present).
3. Look for existing helpers or patterns to reuse instead of inventing new ones.
4. Ask clarifying questions only for decisions that are genuinely the user's (scope,
   trade-offs, product behavior). Resolve everything else from the code or sensible
   defaults, and state the default you picked in the plan. Batch questions; do not
   ask one at a time.

## 4. Write the plan

Use this structure. Keep it concrete: name files, functions, and commands. Cite code as
`path/to/file:line`.

```markdown
## Goal
What will be true when this is done.

## Findings
What the investigation found that shapes the design, with file references.

## Approach
The chosen design in a few sentences, and why. Mention a rejected alternative only if
the user is likely to ask about it.

## Steps
1. <change> in `path/to/file` — what and why.
2. ...

## Risks and open questions
Anything that could break, unknowns, and decisions the user should confirm.

## Verification
The exact commands and checks that will prove the change works (tests, lints, manual
steps).
```

Size the plan to the task: a one-file fix needs a few lines, a cross-cutting change needs
the full structure.

## 5. Wait for approval

- End your turn after presenting the plan. Ask the user to approve, adjust, or reject it.
- If you used a native plan mode, present the plan through its exit or approval tool
  (for example Claude Code's `ExitPlanMode`) so the host can show its approval prompt. In
  T3 Code, `ExitPlanMode` returns an error saying the client captured your plan. That is
  expected: the plan is now on screen for approval, so stop and wait.
- If the user gives feedback, revise the plan and present it again. Stay in plan mode.
- If the user asks a question, answer it and stay in plan mode.
- Leave plan mode only on an explicit go-ahead ("approved", "go ahead", "implement it",
  "do it") or a direct instruction to make a change.

## 6. After approval

- Implement the plan step by step. If you discover that a step is wrong or a better path
  exists, say so briefly and explain the deviation before or as you take it.
- Run the verification steps from the plan and report the results honestly, including
  failures.
