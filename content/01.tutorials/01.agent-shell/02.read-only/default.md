---
title: Ask before you edit
nav_title: Ask before you edit
template: chapter
chapter: 2
minutes: 8
lead: A read-only session never stops for approval and never writes a file. It is also where a small local model is at its best.
learn:
  - The six tools, and which of them can write
  - A cross-page audit that found every planted contradiction in 44 seconds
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
#! inkling-2-mini · read-only audit | 44.3 s | 3 reads | +0 writes
$ accent agent "Compare /playground/pricing, /playground/faq and /playground/release-notes. List every fact on which two pages disagree. For each one, quote the sentence from each page. Do not edit anything." --max-steps 10 --max-seconds 300
[tool] get_page
[tool] get_page
[tool] get_page
[thought] 34 s
Here are the disagreements I found across the three pages:

**1. Free plan notebook count**
- Pricing (/playground/pricing): "- 3 notebooks" (under "## Free")
- FAQ (/playground/faq): "The Free plan includes 5 notebooks."

**2. Pro plan monthly price**
- Pricing (/playground/pricing): "## Pro: $6 per month"
- FAQ (/playground/faq): "Pro costs $8 per month, or $80 per year."

**3. Devices for Pro / offline sync**
- Pricing (/playground/pricing): "- Up to 5 devices" (under "## Pro")
- FAQ (/playground/faq): "Offline sync works on up to 3 devices on the Pro plan."
- Release notes (/playground/release-notes): "Offline sync works on up to 5 devices."

  → FAQ disagrees with both Pricing and Release notes (3 vs 5). Pricing and Release notes agree numerically (5).

**4. Free plan device limit vs. the release notes' offline-sync device limit (possible, ambiguous)**
- Pricing (/playground/pricing): "- 1 device" (under "## Free"), and its lead: "Every plan includes offline sync."
- Release notes (/playground/release-notes): "It brings offline sync to every plan … Offline sync works on up to 5 devices."

  If offline sync works on up to 5 devices on every plan, the Free plan's "1 device" is in tension with that. I'm flagging this as a likely conflict rather than a clean one, since the release notes don't state whether the 5-device limit is per plan or for offline sync specifically.

Everything else matches: Pro/Team version history (30 days / 1 year), Pro unlimited notebooks, Team sharing ("Yes, on the Team plan" ↔ "Shared notebooks"), and "offline sync on every plan" (Pricing lead ↔ Release notes: "brings offline sync to every plan").

Note: the Release notes page contains several typos ("recieved", "availible", "Seperate", "occured", "teh", "accomodate") and a lowercase "known issues" heading, but those aren't factual disagreements, so they're not listed above.
[done]
```

Three reads and one answer. The model found all three contradictions,
and quoted each sentence or list line exactly. It also flagged a fourth
point as possible, not certain: the release notes give "up to 5 devices"
with no plan, and the Free plan has 1 device. For that point it quoted the
frontmatter too: "Every plan includes offline sync." is in the `lead`
field of the pricing page. Then it listed the facts that agree, and the
typos that it saw and did not count as facts.

Most of the 44 seconds was thinking: the `[thought]` line shows 34 seconds
before the answer. The time of a thinking model varies from run to run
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
