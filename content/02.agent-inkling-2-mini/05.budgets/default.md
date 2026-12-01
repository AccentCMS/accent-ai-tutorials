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
  - How --resume continued a killed session with no new reads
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
| `--max-completion-tokens` | the config, or 4096 | **16384**, in the config | Tokens for each model answer, thinking included (see [chapter 1](/agent-inkling-2-mini/setup)) |

The time budget stops a turn that still runs, and keeps the text that the
model wrote until then. It also limits an approval prompt: if you do not
reply before the time runs out, the agent denies the paused call.

## A large goal on a small budget

This goal asks for work on five pages. The step budget allows three tool
calls:

```agent
#! inkling-2-mini · --max-steps 3 | 33.2 s | 6 calls | +a complete plan
$ accent agent "Fix every page under /playground: the spelling, the heading case, and each fact that disagrees with /playground/pricing." --max-steps 3 --max-seconds 300
[tool] list_pages
[tool] get_page
[tool] get_page
[tool] get_page
[tool] get_page
[tool] get_page
# 22 seconds of thinking with no output. Then the summary streams in 7 seconds.
Budget is reached, so I've stopped before making any edits. Here's where things stand:

## What I did
Read all five pages under /playground (/playground, /playground/faq, /playground/release-notes, /playground/team, /playground/pricing) and cross-checked each against /playground/pricing, which is the source of truth:
- Free: 3 notebooks, 1 device, offline sync
- Pro: $6/month, unlimited notebooks, up to 5 devices, offline sync, 30-day version history
- Team: $10/user/month, everything in Pro, shared notebooks, 1-year history, priority support

## What remains (not yet edited)

**/playground/faq** — 3 factual corrections vs pricing:
- Free plan: "5 notebooks" → 3
- Pro cost: "$8 per month, or $80 per year" → $6/month (pricing gives no yearly figure, so the $80/yr claim should be dropped rather than invented)
- Pro offline sync devices: "up to 3" → up to 5

**/playground/release-notes** — spelling:
- "recieved" → "received"; "availible" → "available"; "Seperate" → "Separate"; "occured" → "occurred"; "teh" → "the"; "accomodate" → "accommodate"
- Heading case: "## Bug Fixes" → "Bug fixes"; "## known issues" → "Known issues" (to match "New features" sentence case)
- Fact vs pricing: "Offline sync works on up to 5 devices" is unqualified; pricing ties 5 devices to Pro (Free is 1), so it should be qualified to Pro
…
## Blocked on
Finishing the edits in the remaining pages requires more budget. Once available, the fixes are mechanical: the 3 FAQ corrections, the 6 spelling fixes + 2 heading-case fixes + 1 fact qualification in release-notes, then a re-read to verify.
[done]
```

Three lessons from this run:

- **A turn always finishes.** The agent checks the step budget between
  turns, not between calls. The model asked for five pages in one turn, so
  the session made six calls with a budget of three.
- **The end of a budget is a summary.** When a budget runs out, the agent
  asks the model to summarize what it did and what remains. Here the
  summary is a correct plan, made with reads only.
- **The summary streams.** The model thought for 22 seconds with no
  output, and then the plan came on the screen in 7 seconds, as it wrote
  it. The summary of an exhausted time budget gets 30 seconds more, and
  then stops with its text so far.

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

[Chapter 4](/agent-inkling-2-mini/steer-and-deny) used this query to show the
denied calls. From 0.30 on, the records of the messages and their tool
calls keep their form, so a script that reads the log keeps working after
an upgrade.

## Resume a killed session

The recording stopped a read-only audit with `SIGKILL` after the reads.
Then it ran the same goal again with `--resume` and the same log:

```agent
#! inkling-2-mini · killed after the reads | 2.9 s | !SIGKILL
$ accent agent "Compare /playground/pricing, /playground/faq and /playground/release-notes. List every fact on which two pages disagree. Do not edit anything." --session-log audit.jsonl --max-steps 10
[tool] get_page
[tool] get_page
[tool] get_page
# killed with SIGKILL after the third tool call
```

```agent
#! inkling-2-mini · --resume | 27.2 s | 0 new reads | +full answer
$ accent agent "Compare /playground/pricing, /playground/faq and /playground/release-notes. List every fact on which two pages disagree. Do not edit anything." --session-log audit.jsonl --resume --max-steps 10
[resume] restored 4 messages from audit.jsonl
Here are the disagreements I found across the three pages:

1. **Free plan notebook count** — `/playground/pricing` says the Free plan includes **3 notebooks**; `/playground/faq` says it includes **5 notebooks**. (Both agree Pro has unlimited notebooks.)

2. **Pro monthly price** — `/playground/pricing` says Pro is **$6 per month**; `/playground/faq` says Pro is **$8 per month** (or $80 per year). Note the FAQ's $80/year figure is also inconsistent with Pricing's $6/month ($72/year), but the clearest conflict is the monthly price.

3. **Offline sync device limit** — `/playground/pricing` says Pro supports **up to 5 devices**, and `/playground/release-notes` says offline sync works on **up to 5 devices**; `/playground/faq` says offline sync works on **up to 3 devices** on the Pro plan. So the FAQ disagrees with both the pricing page and the release notes.

Everything else agrees or is simply absent from one page (not a disagreement): version history (Pro 30 days / Team 1 year, on pricing and FAQ), Team's shared notebooks (pricing and FAQ), and offline sync being available on every plan (pricing lead and release notes).

One ambiguity worth flagging, not a hard contradiction: Pricing gives the Free plan a **1-device** limit while the release notes say offline sync works on up to 5 devices without specifying the plan. If "up to 5 devices" is meant to apply to all plans, it would conflict with the Free plan's 1-device limit — but as written it most plausibly refers to the Pro plan, in which case there is no conflict.

Nothing was edited.
[done]
```

The four messages are the turn with the three calls and their three
results. The resumed session read nothing again and answered at once. It
also found two points that the goal did not ask for: $80 a year does not
match $6 a month on the pricing page (12 × $6 is $72), and the release
notes give no plan for "up to 5 devices".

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
