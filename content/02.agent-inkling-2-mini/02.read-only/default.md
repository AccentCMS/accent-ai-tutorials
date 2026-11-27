---
title: Ask before you edit
nav_title: Ask before you edit
template: chapter
chapter: 2
minutes: 8
lead: A read-only session never stops for approval and never writes a file. It is also where a small local model is at its best.
learn:
  - The four tools, and which of them can write
  - A cross-page audit that found every planted contradiction in 40 seconds
  - Read-only goals that are worth a run on any site
menu:
  order: 2
---

## The four tools

The agent gives the model four tools. Three of them only read:

| Tool | What it does | Approval |
|---|---|---|
| `list_pages` | Lists the URL and title of each page, optionally under a prefix | no |
| `get_page` | Returns the title, the frontmatter and the markdown body of one page | no |
| `get_computed` | Returns the computed values that the page's model declares | no |
| `update_body` | Replaces the markdown body of one page | **yes** |

A goal that needs only the first three tools runs from start to end with no
prompt. You can start it and read the answer when it is done.

## A cross-page audit

The practice pages contain three planted contradictions. The pricing page,
the FAQ and the release notes do not agree on some numbers. This goal
asks the model to find them:

```agent
#! inkling-2-mini · read-only audit | 40.5 s | 3 reads | +0 writes
$ accent agent "Compare /playground/pricing, /playground/faq and /playground/release-notes. List every fact on which two pages disagree. For each one, quote the sentence from each page. Do not edit anything." --max-steps 10 --max-seconds 300 --max-completion-tokens 16384
[tool] get_page
[tool] get_page
[tool] get_page
I compared the three pages. Here are the facts on which any two pages disagree (quotes are verbatim):

**1. Free plan notebook count**
- /playground/pricing: "- 3 notebooks" (under "## Free")
- /playground/faq: "The Free plan includes 5 notebooks."

**2. Pro monthly price**
- /playground/pricing: "## Pro: $6 per month"
- /playground/faq: "Pro costs $8 per month, or $80 per year."

**3. Device limit on the Pro plan / offline sync device count**
- /playground/pricing: "- Up to 5 devices" (under "## Pro")
- /playground/faq: "Offline sync works on up to 3 devices on the Pro plan."
- /playground/release-notes: "Offline sync works on up to 5 devices."

Pairwise on this fact:
- Pricing (5) vs FAQ (3): disagree
- FAQ (3) vs release-notes (5): disagree
- Pricing (5) vs release-notes (5): agree — not a disagreement

Notes on what does *not* disagree, for completeness: version history (Pro 30 days / Team 1 year — Pricing and FAQ agree), unlimited Pro notebooks (Pricing and FAQ agree), notebook sharing on Team (Pricing and FAQ agree), and offline sync being available on every plan (Pricing and release-notes agree; FAQ is silent).
…
No edits were made.
[done] I compared the three pages. Here are the facts on which any two pages disagree (quotes are verbatim):
```

Three reads and one answer. The model found all three contradictions,
quoted each sentence exactly, and listed the facts that agree. It did
not change a file:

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
write before it reaches a file. [Chapter 7](/agent-inkling-2-mini/scripting) shows a
recorded run.

## Read-only goals worth a run

Try each of these on the practice pages, and then on your own site:

```bash
accent agent "List the pages under /playground that have no lead in their frontmatter. Do not edit anything." --max-completion-tokens 16384
```

```bash
accent agent "Find every spelling mistake on the pages under /playground. Give the page, the wrong word and the correct word. Do not edit anything." --max-completion-tokens 16384
```

```bash
accent agent "Which headings under /playground do not use sentence case? Give the page and the heading. Do not edit anything." --max-completion-tokens 16384
```

```bash
accent agent "Read /playground/release-notes as a new customer. Which three sentences are unclear, and why? Do not edit anything." --max-completion-tokens 16384
```

> [!TIP]
> Keep the result of an audit. Paste it into the goal of the edit session
> that follows. The model then knows the exact change, and it does not need
> to search again.
