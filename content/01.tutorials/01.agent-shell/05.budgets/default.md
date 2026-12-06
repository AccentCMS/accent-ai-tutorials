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
  - The forced summary as a planning tool, and its exit code
  - How --resume continued a killed session with no new reads
menu:
  order: 5
aliases: ["/agent-inkling-2-mini/budgets/"]
---

## The four budgets

A session stops at the first budget that runs out:

| Flag | Default | For a local model | What it limits |
|---|---|---|---|
| `--max-steps` | 25 | 8 to 12 | Tool calls |
| `--max-tokens` | 200000 | default | All tokens of the session |
| `--max-seconds` | 900 | 300 | Wall-clock time, including the time that you take to reply |
| `--max-completion-tokens` | the config, or 4096 | **16384**, in the config | Tokens for each model answer, thinking included (see [chapter 1](/tutorials/agent-shell/setup)) |

The time budget stops a turn that still runs, and keeps the text that the
model wrote until then. It also limits an approval prompt: if you do not
reply before the time runs out, the agent denies the paused call.

## A large goal on a small budget

This goal asks for work on five pages. The step budget allows three tool
calls:

```agent
#! inkling-2-mini · --max-steps 3 | 24.4 s | 6 calls | +a complete plan · exit code 5
$ accent agent "Fix every page under /playground: the spelling, the heading case, and each fact that disagrees with /playground/pricing." --max-steps 3 --max-seconds 300
[tool] list_pages
[tool] get_page
[tool] get_page
[tool] get_page
[tool] get_page
[tool] get_page
[thought] 11 s
No writes were made yet — I only read the pages. Here's where things stand.

**Source of truth (/playground/pricing):**
- Free: 3 notebooks, 1 device, offline sync
- Pro: $6/month, unlimited notebooks, up to 5 devices, offline sync, 30-day version history
- Team: $10/user/month, everything in Pro, shared notebooks, 1-year version history, priority support

**What needs fixing (per page):**

*/playground/faq* — facts contradicting pricing:
- "Free plan includes 5 notebooks" → 3
- "Pro costs $8 per month" → $6 (the "$80 per year" figure isn't in pricing and can't be verified — needs operator input or removal, not inventing a number)
- "Offline sync works on up to 3 devices on the Pro plan" → 5
- Version-history answers (30 days Pro / 1 year Team) and the Team shared-notebook answer already match pricing — leave alone.

*/playground/release-notes* — spelling:
- "recieved" → "received"
- "availible" → "available"
- "Seperate" → "Separate"
- "occured" → "occurred"
- "teh" → "the"
- "accomodate" → "accommodate"
- Heading case inconsistency: "## New features" / "## Bug Fixes" / "## known issues" → one consistent case
- Fact flag: "Offline sync works on up to 5 devices" — pricing scopes that to Pro (Free is 1 device); needs a qualifier or operator confirmation, not a silent rewrite.

*/playground* and */playground/team* — no spelling errors or pricing facts found; nothing to change.

**Remaining:** Apply the edits (writes above the draft line will pause for operator approval), then verify each page against pricing. One open item needs a human decision: the $80/year figure on the FAQ and the "5 devices" scope on the release notes.
[done]
# exit code 5: a budget ran out; stdout has the summary
```

Three lessons from this run:

- **A turn always finishes.** The agent checks the step budget between
  turns, not between calls. After two turns with one call each, the model
  asked for four pages in one turn, so the session made six calls with a
  budget of three.
- **The end of a budget is a summary.** When a budget runs out, the agent
  asks the model to summarize what it did and what remains. Here the
  summary is a correct plan, made with reads only. It also names the one
  item that needs your decision: "$80 per year" has no match on the
  pricing page.
- **The summary streams.** The model thought for 11 seconds, and then the
  plan came on the screen in about 6 seconds, as it wrote it. The summary
  of an exhausted time budget gets 30 seconds more, and then stops with
  its text so far.
- **The exit code says so.** A session that ends with a budget summary
  exits with code 5, not 0. A script can tell a plan from an answer
  ([chapter 7](/tutorials/agent-shell/scripting)).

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
jq -c 'select(.call) | {tool: .call.name, url: .call.arguments.url, denied: .message.content}' logs/faq-facts.jsonl
```

[Chapter 4](/tutorials/agent-shell/steer-and-deny) used this query to show the
denied calls. The records of the messages and their tool calls keep
their form, so a script that reads the log keeps working after an
upgrade.

## Resume a killed session

The recording stopped a read-only audit with `SIGKILL` after the reads.
Then it ran the same goal again with `--resume` and the same log:

```agent
#! inkling-2-mini · killed after the reads | 2.8 s | !SIGKILL
$ accent agent "Compare /playground/pricing, /playground/faq and /playground/release-notes. List every fact on which two pages disagree. Do not edit anything." --session-log audit.jsonl --max-steps 10
[tool] get_page
[tool] get_page
[tool] get_page
# killed with SIGKILL after the third tool call
```

```agent
#! inkling-2-mini · --resume | 27.6 s | 0 new reads | +full answer
$ accent agent "Compare /playground/pricing, /playground/faq and /playground/release-notes. List every fact on which two pages disagree. Do not edit anything." --session-log audit.jsonl --resume --max-steps 10
[resume] restored 4 messages from audit.jsonl
[thought] 22 s
I compared the three pages. Here are the facts on which two pages disagree:

**1. Free plan notebook count**
- Pricing: 3 notebooks
- FAQ: 5 notebooks
- Release notes: silent

**2. Pro plan monthly price**
- Pricing: $6 per month
- FAQ: $8 per month (or $80 per year)
- Release notes: silent

**3. Offline sync device limit**
- Pricing: Pro plan up to 5 devices (Free plan: 1 device)
- FAQ: offline sync works on up to 3 devices on the Pro plan
- Release notes: offline sync works on up to 5 devices

So pricing vs FAQ disagree (5 vs 3), FAQ vs release notes disagree (3 vs 5), while pricing vs release notes agree (5 vs 5) on the 5-device figure.

One related ambiguity worth flagging: the release notes state flatly that "offline sync works on up to 5 devices" without naming a plan, while pricing says the Free plan is limited to 1 device. That's not a direct numerical contradiction, but the release notes could be read as contradicting the Free plan's 1-device limit.

Facts where the pages agree (for completeness): every plan includes offline sync (pricing lead + release notes "every plan"); version history is 30 days on Pro and 1 year on Team (pricing + FAQ); sharing notebooks is a Team feature (pricing + FAQ).
[done]
```

The four messages are the turn with the three calls and their three
results. The resumed session read nothing again. It thought for 22
seconds and answered. It also flagged a point that the goal did not ask
for: the release notes give no plan for "up to 5 devices".

Rules for `--resume`:

- Give the **same goal** and the **same log**. The goal is not in the log.
- The budget continues from the log. Steps and tokens that the first run
  used still count.
- Without `--resume`, a new session starts from nothing, and appends to the
  same log.
- A kill in the middle of a turn leaves calls with no result in the log.
  The resume runs none of them. It gives each one the result "no result:
  the session stopped before this call ended, so it may not have run",
  and writes it to the log. In a test with a kill after the first of
  three reads, the resumed model read the three pages again.
