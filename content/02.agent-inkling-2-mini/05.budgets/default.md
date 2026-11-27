---
title: Budgets, logs and resume
nav_title: Budgets, logs and resume
template: chapter
chapter: 5
minutes: 10
lead: A budget is more than a safety limit. A tight one turns a large goal into a free plan, and the session log lets a killed session continue where it stopped.
learn:
  - The four budget flags, and values that suit a local model
  - Why --max-steps 3 allowed six tool calls
  - The forced summary as a planning tool
  - How --resume continued a killed session with one read instead of three
menu:
  order: 5
---

## The four budgets

A session stops at the first budget that runs out:

| Flag | Default | For a local model | What it limits |
|---|---|---|---|
| `--max-steps` | 25 | 8 to 12 | Tool calls |
| `--max-tokens` | 200000 | default | All tokens of the session |
| `--max-seconds` | 900 | 300 | Wall-clock time, including the time that you take to reply |
| `--max-completion-tokens` | 4096 | **16384** | Tokens for each model answer, thinking included (see [chapter 1](/agent-inkling-2-mini/setup)) |

The time budget also limits an approval prompt. If you do not reply before
the time runs out, the agent denies the paused call.

## A large goal on a small budget

This goal asks for work on five pages. The step budget allows three tool
calls:

```agent
#! inkling-2-mini · --max-steps 3 | 49.1 s | 6 calls | +a complete plan
$ accent agent "Fix every page under /playground: the spelling, the heading case, and each fact that disagrees with /playground/pricing. Call update_body with dry_run set to false. Do not preview." --max-steps 3 --max-seconds 300 --max-completion-tokens 16384
[tool] list_pages
[tool] get_page
[tool] get_page
[tool] get_page
[tool] get_page
[tool] get_page
**Status: exploration done, no edits made yet.** Budget was reached before any `update_body` calls could be made, so nothing has been written to the site. Here's the full picture.

**Accomplished**
- Listed all pages under /playground and read each one (pricing, playground, faq, release-notes, team).
- Identified the issues against /playground/pricing as the source of truth.

**Planned fixes (not yet applied)**

- **FAQ** (/playground/faq) — fact errors vs. pricing:
  - "Free plan includes 5 notebooks" → 3 notebooks
  - "Pro costs $8 per month" → $6 per month (the "$80 per year" figure is not confirmed by pricing and is inconsistent with $6/month — would drop it and flag it)
  - "Offline sync works on up to 3 devices on the Pro plan" → up to 5 devices
- **Release notes** (/playground/release-notes):
  - Spelling: recieved→received, availible→available, Seperate→Separate, occured→occurred, teh→the, accomodate→accommodate
  - Heading case: "## Bug Fixes"→"## Bug fixes", "## known issues"→"## Known issues" (normalize with "New features")
…
**Remaining**
- Apply the FAQ and release-notes fixes via `update_body` with `dry_run: false` (and confirm nothing else needs touching). No previews were requested or run.
[done] **Status: exploration done, no edits made yet.** Budget was reached before any `update_body` calls could be made, so nothing has been written to the site. Here's the full picture.
```

Two lessons from this run:

- **A turn always finishes.** The agent checks the step budget between
  turns, not between calls. The model asked for five pages in one turn, so
  the session made six calls with a budget of three.
- **The end of a budget is a summary.** When a budget runs out, the agent
  asks the model to summarize what it did and what remains. Here the
  summary is a correct plan, made with reads only.

> [!TIP]
> Use a tiny step budget as a planning mode: `--max-steps 2` on a large
> goal. Read the plan. Then run one small, exact goal for each part of it.

## The session log

Each session appends to a JSONL log. Each tool call is one line, with its
arguments and its result. The default file is `.agent-session.jsonl` in the
site directory, and every session appends to the same file. Give each task
its own log:

```bash
accent agent "…" --session-log logs/faq-facts.jsonl
```

Then ask the log what happened:

```bash
jq -c 'select(.call) | {tool: .call.name, url: .call.arguments.url}' logs/faq-facts.jsonl
```

This query is how [chapter 3](/agent-inkling-2-mini/first-edit) found the four
approved dry runs.

> [!WARNING]
> The log format is not stable yet. A later release can change it. Use it
> to inspect a session, not as a permanent record.

## Resume a killed session

The recording stopped a read-only audit with `SIGKILL` after the second
tool call. Then it ran the same goal again with `--resume` and the same
log:

```agent
#! inkling-2-mini · killed after two calls | !SIGKILL
$ accent agent "Compare /playground/pricing, /playground/faq and /playground/release-notes. List every fact on which two pages disagree. Do not edit anything." --session-log audit.jsonl --max-steps 10 --max-completion-tokens 16384
[tool] get_page
[tool] get_page
# killed with SIGKILL after the second tool call
```

```agent
#! inkling-2-mini · --resume | 39 s | 1 read instead of 3 | +full answer
$ accent agent "Compare /playground/pricing, /playground/faq and /playground/release-notes. List every fact on which two pages disagree. Do not edit anything." --session-log audit.jsonl --resume --max-steps 10 --max-completion-tokens 16384
[resume] restored 2 messages from audit.jsonl
[tool] get_page
I compared the three pages (no edits made). Here are the facts where two pages disagree:
…
**Secondary tension (not a clean numeric contradiction):**
- Release notes state offline sync is brought to **every plan** and works on **up to 5 devices**, while Pricing says the Free plan allows only **1 device**. If the release notes' 5-device limit applied to the Free plan, that would contradict the Free plan's 1-device cap — worth flagging, though the release note may simply be describing the Pro/Team behavior.
…
[done] I compared the three pages (no edits made). Here are the facts where two pages disagree:
```

The log already held the pricing page and the FAQ. The resumed session read
only the release notes, and then answered. It also flagged a problem that
no other run reported: the release notes say "up to 5 devices" with no
plan, but the Free plan allows 1.

Rules for `--resume`:

- Give the **same goal** and the **same log**. The goal is not in the log.
- The budget continues from the log. Steps and tokens that the first run
  used still count.
- Without `--resume`, a new session starts from nothing, and appends to the
  same log.
