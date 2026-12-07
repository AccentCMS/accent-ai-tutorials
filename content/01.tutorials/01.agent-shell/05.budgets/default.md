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
#! inkling-2-mini · --max-steps 3 | 26.9 s | 3 calls | +a correct summary · exit code 5
$ accent agent "Fix every page under /tutorials/agent-shell/playground: the spelling, the heading case, and each fact that disagrees with /tutorials/agent-shell/playground/pricing." --max-steps 3 --max-seconds 300
[tool] list_pages
[tool] get_page
[tool] get_page
[thought] 15 s
Here's where things stand — no pages have been edited yet, so nothing is fixed or approved-to-write.

**Accomplished:**
- Listed all pages under `/tutorials/agent-shell/playground` (5 total): the playground index, `faq`, `pricing` (reference), `release-notes`, `team`.
- Read the pricing page, which is the source of truth:
  - Free: 3 notebooks, 1 device, offline sync
  - Pro: $6/month — unlimited notebooks, up to 5 devices, offline sync, 30-day version history
  - Team: $10 per user per month — everything in Pro, shared notebooks, 1-year version history, priority support
- Read the playground index page. It's a meta/instructions page (describes the practice pages, reset command) with no plan facts — likely not needing changes, but its spelling/heading style still needs a pass.

**Remaining:**
1. Read `faq`, `release-notes`, and `team` (and re-check the index) to audit spelling, heading case, and any factual claims (plan names, prices, notebook/device limits, version-history length, support tiers) against the pricing page.
2. Apply fixes: correct spelling, normalize heading case, and align any contradictory facts with the pricing page. Leave the pricing page itself unchanged as the reference.
3. Note that the pricing page is marked `noindex: true` and the whole playground is a noindex practice area, so no status/publish changes are in scope.
4. Any page writes will pause for operator approval before they take effect.

**Blocked/pending:** the remaining three page reads and all edits — budget reached, so this is where the work stops. The pricing facts and the full page inventory above are ready to resume from.
[done]
```

Three lessons from this run:

- **A turn always finishes.** The agent checks the step budget between
  turns, not between calls. Here each turn had one call, so the session
  stopped after three. When the model asks for several pages in one turn,
  all of those calls run, and the session can make more calls than the
  budget.
- **The end of a budget is a summary.** When a budget runs out, the agent
  asks the model to summarize what it did and what remains. Here the
  summary is correct, made with reads only: the facts of the pricing page,
  the pages still to read, and the fixes still to make. No page changed.
- **The summary streams.** The model thought for 15 seconds, and then the
  summary came on the screen in about 6 seconds, as it wrote it. The summary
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
#! inkling-2-mini · killed after the reads | 2.7 s | !SIGKILL
$ accent agent "Compare /tutorials/agent-shell/playground/pricing, /tutorials/agent-shell/playground/faq and /tutorials/agent-shell/playground/release-notes. List every fact on which two pages disagree. Do not edit anything." --session-log audit.jsonl --max-steps 10
[tool] get_page
[tool] get_page
[tool] get_page
# killed with SIGKILL after the third tool call
```

```agent
#! inkling-2-mini · --resume | 62.1 s | 0 new page reads | +full answer
$ accent agent "Compare /tutorials/agent-shell/playground/pricing, /tutorials/agent-shell/playground/faq and /tutorials/agent-shell/playground/release-notes. List every fact on which two pages disagree. Do not edit anything." --session-log audit.jsonl --resume --max-steps 10
[resume] restored 4 messages from audit.jsonl
[thought] 18 s
[tool] get_computed
[tool] get_computed
[tool] get_computed
[thought] 36 s
Here is what I found. No edits made.

## Facts on which the pages disagree

**Pricing vs FAQ**
- Free plan notebooks: Pricing says **3 notebooks**; FAQ says the Free plan includes **5 notebooks**.
- Pro price: Pricing says **$6 per month**; FAQ says Pro costs **$8 per month** (or $80 per year).
- Pro devices / offline sync: Pricing says Pro allows **up to 5 devices**; FAQ says offline sync works on **up to 3 devices** on the Pro plan.

**Pricing vs release notes**
- Free plan devices: Pricing gives the Free plan **1 device**; release notes say "Offline sync works on up to 5 devices" while also stating offline sync is brought to every plan (and Pricing's own lead says every plan includes offline sync). If the Free plan's offline sync is the same feature, these conflict. (Pro-plan device limits otherwise agree: Pricing's "Up to 5 devices" matches the release notes' "up to 5 devices.")

**FAQ vs release notes**
- Offline sync devices: FAQ says **up to 3 devices on the Pro plan**; release notes say **up to 5 devices** (no plan qualifier).

## Facts that agree (for reference)
- Version history: Pricing (Pro 30 days, Team 1 year) matches FAQ (Pro 30 days, Team 1 year).
- Notebook sharing: Pricing (Team includes shared notebooks) matches FAQ ("Yes, on the Team plan").
- Offline sync on all plans: Pricing lead ("Every plan includes offline sync") matches release notes ("It brings offline sync to every plan").

## Notes (not cross-page disagreements)
- The release notes claim "more than thirty bug fixes" but list only three bug fixes — an internal inconsistency within that page, not a disagreement with the other two.
- The FAQ's "$80 per year" is not contradicted by Pricing (which gives only the monthly figure), but it is not supported by any other page either.
[done]
```

The four messages are the turn with the three calls and their three
results. The resumed session read no page again. It thought for 18
seconds, called `get_computed` for each of the three pages (they have no
computed values), thought for 36 seconds more, and answered. It found the
three contradictions, and added notes that the goal did not ask for: the
release notes promise "more than thirty bug fixes" but list three, and no
other page confirms "$80 per year".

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
