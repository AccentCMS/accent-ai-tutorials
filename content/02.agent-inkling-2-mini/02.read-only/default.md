---
title: Ask before you edit
nav_title: Ask before you edit
template: chapter
chapter: 2
minutes: 8
lead: A read-only session never stops for approval and never writes a file. It is also where a small local model is at its best.
learn:
  - The five tools, and which of them can write
  - A cross-page audit that found every planted contradiction in 20 seconds
  - Read-only goals that are worth a run on any site
menu:
  order: 2
---

## The five tools

The agent gives the model five tools. Three of them only read:

| Tool | What it does | Approval |
|---|---|---|
| `list_pages` | Lists the URL and title of each page, optionally under a prefix | no |
| `get_page` | Returns the title, some frontmatter fields, and the whole markdown body of one page | no |
| `get_computed` | Returns the computed values that the page's model declares | no |
| `update_body` | Replaces the markdown body of one page | **yes** |
| `update_frontmatter` | Sets or removes frontmatter fields of one page | **yes** |

A goal that needs only the first three tools runs from start to end with no
prompt. You can start it and read the answer when it is done.

`get_page` gives only five frontmatter fields: `title`, `status`, `tags`,
`date` and `author`. The model does not see a field such as `lead` (see
[chapter 8](/agent-inkling-2-mini/limits)).

## A cross-page audit

The practice pages contain three planted contradictions. The pricing page,
the FAQ and the release notes do not agree on some numbers. This goal
asks the model to find them:

```agent
#! inkling-2-mini · read-only audit | 20.2 s | 3 reads | +0 writes
$ accent agent "Compare /playground/pricing, /playground/faq and /playground/release-notes. List every fact on which two pages disagree. For each one, quote the sentence from each page. Do not edit anything." --max-steps 10 --max-seconds 300
[tool] get_page
[tool] get_page
[tool] get_page
I compared the three pages. Here are the factual disagreements (quotes from each page):

**1. Free plan notebooks**
- Pricing (/playground/pricing): "3 notebooks" (under "## Free")
- FAQ (/playground/faq): "The Free plan includes 5 notebooks."

(Release notes make no claim about Free plan notebooks.)

**2. Pro plan price**
- Pricing (/playground/pricing): "## Pro: $6 per month"
- FAQ (/playground/faq): "Pro costs $8 per month, or $80 per year."

(Release notes make no claim about price.)

**3. Offline sync device limit**
- Pricing (/playground/pricing): "Up to 5 devices" (under Pro)
- FAQ (/playground/faq): "Offline sync works on up to 3 devices on the Pro plan."
- Release notes (/playground/release-notes): "Offline sync works on up to 5 devices."

Pricing and release notes agree with each other (5 devices); FAQ disagrees with both.

**Facts that agree (not disagreements, for reference):**
- Version history: Pricing ("Version history for 30 days" on Pro, "Version history for 1 year" on Team) and FAQ ("Pro keeps the version history for 30 days. Team keeps it for 1 year.") match.
…
No other facts were contradicted across the three pages; anything the release notes say (e.g., the toolbar, the drag-and-drop notebook feature, bug fixes) isn't stated on the other two pages, so there's nothing to compare against.
[done]
```

Three reads and one answer. The model found all three contradictions,
quoted each sentence exactly, and listed the facts that agree. It did not
change a file:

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
