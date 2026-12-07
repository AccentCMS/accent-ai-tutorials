---
title: Ask before you edit
nav_title: Ask before you edit
template: chapter
chapter: 2
minutes: 8
lead: A read-only session never stops for approval and never writes a file. It is also where a small local model is at its best.
learn:
  - The six tools, and which of them can write
  - A cross-page audit that found every planted contradiction in 57 seconds
  - Read-only goals that are worth a run on any site
menu:
  order: 2
aliases: ["/agent-inkling-2-mini/read-only/"]
---

## The six tools

The agent gives the model six tools. Three of them only read, two write,
and one asks you:

| Tool | What it does | Approval |
|---|---|---|
| `list_pages` | Lists the URL and title of each page, optionally under a prefix | no |
| `get_page` | Returns the title, the status, each frontmatter field, and the whole markdown body of one page | no |
| `get_computed` | Returns the computed values that the page's model declares | no |
| `update_body` | Replaces the markdown body of one page | **yes** |
| `update_frontmatter` | Sets or removes frontmatter fields of one page | **yes** |
| `ask_user` | Asks you a question, and takes your next line as the answer | no, you answer |

A goal that needs only the read tools runs from start to end with no
approval prompt. You can start it and read the answer when it is done. A
model that does not understand the goal can still ask you a question
([chapter 4](/tutorials/agent-shell/steer-and-deny) shows one).

`get_page` gives each frontmatter field of the file, such as `lead`, with
its value. These are the fields that `update_frontmatter` can set. The
status of the page has a key of its own, also when the file has no
`status` line.

## A cross-page audit

The practice pages contain three planted contradictions. The pricing page,
the FAQ and the release notes do not agree on some numbers. This goal
asks the model to find them:

```agent
#! inkling-2-mini · read-only audit | 57.0 s | 6 reads | +0 writes
$ accent agent "Compare /tutorials/agent-shell/playground/pricing, /tutorials/agent-shell/playground/faq and /tutorials/agent-shell/playground/release-notes. List every fact on which two pages disagree. For each one, quote the sentence from each page. Do not edit anything." --max-steps 10 --max-seconds 300
[tool] get_page
[tool] get_page
[tool] get_page
[thought] 22 s
[tool] get_computed
[tool] get_computed
[tool] get_computed
[thought] 22 s
Here are the disagreements across the three pages. (No edits made.)

**1. Free plan notebook count — Pricing vs FAQ**
- Pricing (`## Free`): "- 3 notebooks"
- FAQ (`## How many notebooks does the Free plan include?`): "The Free plan includes 5 notebooks."

**2. Pro monthly price — Pricing vs FAQ**
- Pricing (`## Pro: $6 per month`): "Pro: $6 per month"
- FAQ (`## How much does Pro cost?`): "Pro costs $8 per month, or $80 per year."

**3. Pro plan device limit — Pricing vs FAQ**
- Pricing (`## Pro: $6 per month`): "- Up to 5 devices"
- FAQ (`## On how many devices does offline sync work?`): "Offline sync works on up to 3 devices on the Pro plan."

**4. Device limit for offline sync — FAQ vs Release notes**
- FAQ (`## On how many devices does offline sync work?`): "Offline sync works on up to 3 devices on the Pro plan."
- Release notes (`## New features`): "Offline sync works on up to 5 devices."

**5. Free plan device limit — Pricing vs Release notes (ambiguous, flagged)**
- Pricing (`## Free`): "- 1 device"
- Release notes (`## New features`): "Offline sync works on up to 5 devices." — This sentence is unqualified by plan; if read as applying to all plans, it conflicts with the Free plan's 1-device limit. It is consistent with the Pro plan's 5 devices, so it may simply be a general statement about Pro. Worth flagging rather than asserting.

Facts that agree (not listed as disagreements): version history (Pro 30 days, Team 1 year), shared notebooks on Team, offline sync on every plan, and the Free plan including offline sync.
[done]
```

Six reads and one answer. The model read the three pages, and then
called `get_computed` for each of them. These pages declare no model, so
the three calls returned no values, and the answer did not need them. The
model found all three contradictions, and quoted each sentence or list
line exactly. It gave the device count twice: the FAQ against the pricing
page, and the FAQ against the release notes. It also flagged a fifth
point as possible, not certain: the release notes give "up to 5 devices"
with no plan, and the Free plan has 1 device. Then it listed the facts
that agree.

Most of the 57 seconds was thinking: the two `[thought]` lines show
22 seconds each. The time of a thinking model varies from run to run
(see [chapter 1](/tutorials/agent-shell/setup)). The session did not change
a file:

```bash
git status --short content
```

No output means no change.

## Why this goal works

- **It names the pages.** The model read three pages instead of the whole
  site.
- **It defines the result.** "Quote the sentence from each page" gives an
  answer that you can check in seconds.
- **It says what not to do.** "Do not edit anything" kept the session
  read-only.

"Do not edit anything" is a request to the model, not a lock. To make
writes impossible, close stdin. With `</dev/null`, the agent denies every
write before it reaches a file. [Chapter 7](/tutorials/agent-shell/scripting) shows a
recorded run.

## Read-only goals worth a run

Try each of these on the practice pages, and then on your own site:

```bash
accent agent "List the pages under /tutorials/agent-shell/playground that have no date in their frontmatter. Do not edit anything."
```

```bash
accent agent "Find every spelling mistake on the pages under /tutorials/agent-shell/playground. Give the page, the wrong word and the correct word. Do not edit anything."
```

```bash
accent agent "Which headings under /tutorials/agent-shell/playground do not use sentence case? Give the page and the heading. Do not edit anything."
```

```bash
accent agent "Read /tutorials/agent-shell/playground/release-notes as a new customer. Which three sentences are unclear, and why? Do not edit anything."
```

> [!TIP]
> Keep the result of an audit. Paste it into the goal of the edit session
> that follows. The model then knows the exact change, and it does not need
> to search again.
