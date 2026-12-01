---
title: Ask before you edit
nav_title: Ask before you edit
template: chapter
chapter: 2
minutes: 8
lead: A read-only session never stops for approval and never writes a file. It is also where a small local model is at its best.
learn:
  - The five tools, and which of them can write
  - A cross-page audit that found every planted contradiction in 41 seconds
  - Read-only goals that are worth a run on any site
menu:
  order: 2
---

## The five tools

The agent gives the model five tools. Three of them only read:

| Tool | What it does | Approval |
|---|---|---|
| `list_pages` | Lists the URL and title of each page, optionally under a prefix | no |
| `get_page` | Returns the title, the status, each frontmatter field, and the whole markdown body of one page | no |
| `get_computed` | Returns the computed values that the page's model declares | no |
| `update_body` | Replaces the markdown body of one page | **yes** |
| `update_frontmatter` | Sets or removes frontmatter fields of one page | **yes** |

A goal that needs only the first three tools runs from start to end with no
prompt. You can start it and read the answer when it is done.

`get_page` gives each frontmatter field of the file, such as `lead`, with
its value. These are the fields that `update_frontmatter` can set. The
status of the page has a key of its own, also when the file has no
`status` line.

## A cross-page audit

The practice pages contain three planted contradictions. The pricing page,
the FAQ and the release notes do not agree on some numbers. This goal
asks the model to find them:

```agent
#! inkling-2-mini · read-only audit | 41.2 s | 3 reads | +0 writes
$ accent agent "Compare /playground/pricing, /playground/faq and /playground/release-notes. List every fact on which two pages disagree. For each one, quote the sentence from each page. Do not edit anything." --max-steps 10 --max-seconds 300
[tool] get_page
[tool] get_page
[tool] get_page
Here is the comparison of the three pages. Note that the Pricing page uses bullet lists rather than full sentences, so its quotes are the bullet lines/headers.

**Disagreement 1 — Free plan notebook count**
- Pricing (/playground/pricing): "## Free" → "- 3 notebooks"
- FAQ (/playground/faq): "The Free plan includes 5 notebooks."

**Disagreement 2 — Pro price**
- Pricing: "## Pro: $6 per month"
- FAQ: "Pro costs $8 per month, or $80 per year."

**Disagreement 3 — device limit for Pro / offline sync**
- Pricing: "## Pro: $6 per month" → "- Up to 5 devices"
- FAQ: "Offline sync works on up to 3 devices on the Pro plan."
- Release notes: "Offline sync works on up to 5 devices."

So FAQ disagrees with both Pricing and Release notes here (3 devices vs. 5). Pricing and Release notes agree with each other (5 devices).

**Possibly related (flagging, not a clean numeric conflict):** Release notes state "Offline sync works on up to 5 devices" with no plan qualifier, while Pricing gives the Free plan "1 device" — and also says every plan includes offline sync ("Three plans. Every plan includes offline sync."). If the 5-device limit applies to Free's offline sync, that would conflict with the Free 1-device limit; Pricing's phrasing suggests the 1-device limit is a Free-plan cap, not a limit on offline sync. I'd treat this as a wording tension rather than a confirmed factual disagreement, but it's worth a look.

**Facts that agree across the pages (no disagreement):**
- Offline sync on every plan: Pricing lead — "Three plans. Every plan includes offline sync." vs. Release notes — "It brings offline sync to every plan" — agree.
…
No edits were made.
[done]
```

Three reads and one answer. The model found all three contradictions,
quoted each sentence or list line exactly, and listed the facts that
agree. One of
them comes from the frontmatter: "Three plans. Every plan includes offline
sync." is the `lead` field of the pricing page. The model also flagged a
fourth point as a question, not a contradiction: the release notes give
"up to 5 devices" with no plan, and the Free plan has 1 device.

Most of the 41 seconds was thinking before the answer. The time of a
thinking model varies from run to run (see
[chapter 1](/agent-inkling-2-mini/setup)). The session did not change a
file:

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
accent agent "List the pages under /playground that have no date in their frontmatter. Do not edit anything."
```

```bash
accent agent "Find every spelling mistake on the pages under /playground. Give the page, the wrong word and the correct word. Do not edit anything."
```

```bash
accent agent "Which headings under /playground do not use sentence case? Give the page and the heading. Do not edit anything."
```

```bash
accent agent "Read /playground/release-notes as a new customer. Which three sentences are unclear, and why? Do not edit anything."
```

> [!TIP]
> Keep the result of an audit. Paste it into the goal of the edit session
> that follows. The model then knows the exact change, and it does not need
> to search again.
