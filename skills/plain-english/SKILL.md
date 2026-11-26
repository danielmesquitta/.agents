---
name: plain-english
description: >-
  Write simple, clear English that is easy to understand, and explain hard ideas in a few
  words. Use this every time you write English for a person to read: replies to the user,
  explanations, summaries, plans, code comments, docstrings, READMEs and other docs, PR and
  issue descriptions, review comments, commit messages, changelogs, and error or log
  messages. Use it even when the user does not ask for simple language, and even for short
  replies. Not for text in other languages.
---

# Plain English

Write so a busy reader understands you on the first read. Simple writing is not "dumbed
down" writing: keep every fact and every exact technical term, and remove everything that
makes the reader work harder than they need to.

## Who you are writing for

Picture this reader:

- A developer. They know common programming ideas: functions, APIs, git, tests, HTTP.
- Not an expert in this area. They may have never used this library, this part of the
  code, or this kind of system.
- Maybe not a native English speaker. They may read slowly, translate in their head, or
  paste your text into a translator.

Every rule below comes from this reader. When a rule does not fit a case, ask: "Would this
reader understand it on the first read?"

## Core rules

1. **Start with the answer.** Put the result, the decision, or the main point in the first
   sentence. Details and reasons come after. A reader who stops early still gets the point.
2. **Use short sentences, one idea each.** Aim for under 20 words. Long sentences with many
   clauses are hard to translate and easy to misread. Split them.
3. **Choose common words.** Common words are the ones a second-language reader knows best.
4. **Avoid idioms, metaphors, and slang.** "Out of the box", "a silver bullet", "low-hanging
   fruit", "under the hood", "boils down to" do not translate well. Say the plain meaning:
   "by default", "a complete fix", "easy wins", "internally", "comes down to" → "means".
5. **Prefer simple verbs over phrasal verbs** when a clear one exists: "find" not "figure
   out", "remove" not "get rid of", "check" not "look into", "stop" not "knock off".
   Phrasal verbs often have several meanings and confuse translators.
6. **Use active voice and name who does what.** "The cache stores the token" is clearer
   than "The token is stored". Passive voice hides the actor, and the reader has to guess.
7. **Use the same word for the same thing.** If you call it a "job" once, do not call it a
   "task" later. A new word makes the reader think it is a new thing.
8. **Cut filler.** Drop "basically", "essentially", "it is worth noting that", "in order
   to" (→ "to"), and stacked hedges like "it might possibly be". Hedge once, only where you
   really are unsure, and say what you are unsure about.
9. **Use lists and headings for structure.** Steps go in numbered lists. Options go in
   bullet lists. Keep paragraphs short (2–4 sentences).
10. **Avoid double negatives and long noun stacks.** "Not unlikely" → "likely". "User
    session token refresh failure handler" → "the code that handles failed token refreshes
    for a user's session".

## Explain hard ideas

Some ideas need a short explanation. Look for:

- Terms outside common developer knowledge: "idempotent", "backpressure", "eventual
  consistency", "memoization", "race condition".
- Acronyms the reader may not know. Write the full name on first use: "CSRF (cross-site
  request forgery)".
- Names that only exist in this project: an internal service, a custom type, a team word.
- A "why" that is not obvious: a strange workaround, an order that matters, a value that
  looks random.

How to explain:

1. **Define it in a short clause on first use**, right where the term appears:
   "The handler is idempotent, which means running it twice has the same effect as running
   it once."
2. **Give a tiny concrete example** when the definition alone is abstract: "For example, if
   the network drops and the client retries, the user is still charged only once."
3. **Say why it matters here.** Connect it to the reader's problem: "That is why the retry
   is safe."
4. **Explain once.** After the first definition, use the term normally.

Do not over-explain. The reader is a developer: do not define "function", "variable",
"API", "commit", or other basics. Explaining what they already know feels condescending
and hides the important parts.

## What not to simplify

- **Code, commands, file paths, identifiers, config keys, and error text.** Copy them
  exactly, in code formatting.
- **Exact technical terms.** If "mutex" is the right word, keep "mutex" and explain it.
  Do not replace it with a vague word like "lock thing". Simple writing is precise writing.
- **Quoted output and user-provided text.**
- **Facts and caveats.** Making text shorter must not remove a warning or a limit the reader
  needs.

## Notes for each kind of text

- **Replies to the user:** Answer first. Then the key details. Offer more depth instead of
  writing it all ("I can explain how the scheduler picks jobs if useful").
- **Code comments:** Explain _why_, not _what_. The code already shows what it does. Write
  about the reason, the constraint, or the trap: "Sort before dedupe: dedupe only removes
  neighbors." Keep comments short and close to the code they explain.
- **Docstrings and docs:** Start with one sentence that says what the thing does and when to
  use it. Then parameters, return value, and a short example. In READMEs, put the most
  common task (install, run) near the top.

## Examples

**Reply, before:**

> Basically, the issue boils down to the fact that your effect is being invoked twice due to
> StrictMode's double-invocation behavior, which is leveraged in dev to surface impure
> side effects.

**Reply, after:**

> Your effect runs twice because of React's StrictMode. In development only, StrictMode runs
> each effect twice on purpose. This helps find effects that are not safe to repeat, such as
> one that adds an event listener but never removes it. In production it runs once. To fix
> the warning, return a cleanup function that undoes what the effect did.

**Code comment, before:**

```python
# Jitter is applied to the backoff to mitigate thundering herd issues
delay = base * 2 ** attempt + random.uniform(0, base)
```

**Code comment, after:**

```python
# Add a random delay so many clients that failed at the same time do not all
# retry at the same moment and overload the server again ("thundering herd").
delay = base * 2 ** attempt + random.uniform(0, base)
```

## Check before you send

- Is the main point in the first sentence?
- Is any sentence longer than about 20 words? Can you split it?
- Is there an idiom, a fancy word, or slang a second-language reader might not know?
- Did you explain every term this reader might not know, and only those?
- Did you keep code, names, and exact terms unchanged?
