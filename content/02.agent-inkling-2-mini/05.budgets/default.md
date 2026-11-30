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
#! inkling-2-mini · --max-steps 3 | 32.4 s | 6 calls | +a complete plan
$ accent agent "Fix every page under /playground: the spelling, the heading case, and each fact that disagrees with /playground/pricing." --max-steps 3 --max-seconds 300
[tool] list_pages
[tool] get_page
[tool] get_page
[tool] get_page
[tool] get_page
[tool] get_page
# 27 seconds with no output: the summary turn is not streamed
Budget is reached, so here's where things stand. **No edits have been made yet** — I've only read the pages. Nothing has been written or published.

## What I did
Read all five pages under /playground and took /playground/pricing as the source of truth:
…
## What remains (findings to fix)

**/playground/faq** — needs the most work:
- Spelling: none apparent, but facts disagree with pricing:
  - "Free plan includes 5 notebooks" → should be **3**
  - "Pro costs $8 per month, or $80 per year" → should be **$6 per month** (drop the unverified $80/year figure)
  - "Offline sync works on up to 3 devices on Pro" → should be **up to 5**
  - Version history (30 days Pro / 1 year Team) and "share a notebook on Team" — both match pricing, leave alone

**/playground/release-notes** — spelling and heading case:
- "recieved" → "received"; "availible" → "available"; "Seperate" → "Separate"; "occured" → "occurred"; "teh" → "the"; "accomodate" → "accommodate"
- Headings: "## Bug Fixes" → "Bug fixes"; "## known issues" → "Known issues"
…
## Remaining
Apply the fixes above (spelling + heading case + the three fact corrections in FAQ), then re-read the pages to verify. Note that writes above the draft line pause for operator approval, so edits will need confirmation before they land.
[done]
```

Three lessons from this run:

- **A turn always finishes.** The agent checks the step budget between
  turns, not between calls. The model asked for five pages in one turn, so
  the session made six calls with a budget of three.
- **The end of a budget is a summary.** When a budget runs out, the agent
  asks the model to summarize what it did and what remains. Here the
  summary is a correct plan, made with reads only.
- **The summary comes all at once.** Each other turn is a stream, but the
  summary turn is not. The session showed nothing for 27 seconds, and then
  the whole plan.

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
#! inkling-2-mini · --resume | 41.7 s | 0 new reads | +full answer
$ accent agent "Compare /playground/pricing, /playground/faq and /playground/release-notes. List every fact on which two pages disagree. Do not edit anything." --session-log audit.jsonl --resume --max-steps 10
[resume] restored 4 messages from audit.jsonl
Here's the comparison. No edits made.

## Facts on which the three pages disagree

| Fact | /playground/pricing | /playground/faq | /playground/release-notes |
|---|---|---|---|
| Free plan notebooks | 3 | 5 | (not stated) |
| Pro monthly price | $6 per month | $8 per month (or $80/year) | (not stated) |
| Pro device limit (offline sync) | Up to 5 devices | Up to 3 devices | Up to 5 devices |
…
## One ambiguity worth flagging (not a hard disagreement)

The release notes say "Offline sync works on up to 5 devices" without qualification. Read globally, that would conflict with pricing's Free plan (1 device); read as the Pro limit, it matches pricing and conflicts with the FAQ's "3 devices." I'd treat the FAQ's 3-device figure as the outlier against both the pricing page and the release notes.

Also, as an internal note (not a cross-page conflict): the FAQ's own figures are inconsistent — $8/month implies $96/year, not $80/year.
[done]
```

The four messages are the turn with the three calls and their three
results. The resumed session read nothing again and answered at once. It
also found two problems that the goal did not ask for: the release notes
give no plan for "up to 5 devices", and $80 a year does not match $8 a
month.

Rules for `--resume`:

- Give the **same goal** and the **same log**. The goal is not in the log.
- The budget continues from the log. Steps and tokens that the first run
  used still count.
- Without `--resume`, a new session starts from nothing, and appends to the
  same log.
- A kill in the middle of a turn leaves calls with no result in the log.
  In a test, Ollama accepted such a history, and the model read the
  missing pages again. A hosted provider can refuse it (see
  [chapter 8](/agent-inkling-2-mini/limits)).
