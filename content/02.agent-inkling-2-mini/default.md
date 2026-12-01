---
title: accent agent with inkling-2-mini
nav_title: accent agent with inkling-2-mini
template: guide
headline: Edit your site with inkling-2-mini. Stay in control.
highlight: inkling-2-mini
lead: A hands-on tutorial for accent agent with inkling-2-mini through Ollama. Ask before you edit, read each diff before you approve it, and script the boring parts. Every session on these pages ran on this site.
guide: 1
sessions: 16
stack:
  - accent 0.30
  - Ollama
  - inkling-2-mini
menu:
  order: 2
---

## What you need

You need `accent` 0.30 or later, [Ollama](https://ollama.com), and a model
that can call tools. The examples use `inkling-2-mini`. Chapter 1 compares it
with `gemma4:31b-it-q8_0`.

## How a session works

You give `accent agent` a goal. The agent sends the goal and five tool
descriptions to the model. The model calls tools to read pages. When it
wants to write, the session shows you the diff of the write and waits.

```mermaid
sequenceDiagram
  participant You
  participant Agent as accent agent
  participant Model as Model (Ollama)
  participant Site as content/
  You->>Agent: goal
  loop until the model answers without a tool call
    Agent->>Model: messages and tool list
    Model-->>Agent: tool call
    alt read: list_pages, get_page, get_computed
      Agent->>Site: read
      Site-->>Agent: page data
    else write: update_body, update_frontmatter
      Agent->>You: approval needed, with the diff
      You-->>Agent: approve, deny, or new text
      Agent->>Site: write (only after approve)
    end
  end
  Agent->>You: the final answer, then done
```

The session ends when the model answers without a tool call, or when a
budget runs out. Then you look at `git diff`.

## Five rules from sixteen sessions

<ol class="rules">
<li><strong>Put the site under git before the first session.</strong> The prompt shows each write, but <code>git diff</code> shows the whole session in one place, and <code>git restore</code> is your undo.</li>
<li><strong>Ask before you edit.</strong> A read-only goal never asks for approval and finds real problems. <a href="/agent-inkling-2-mini/read-only/">Chapter 2</a></li>
<li><strong>Read the diff at the prompt.</strong> The prompt shows each write before it happens. For six spelling fixes it said <code>6 removed, 6 added</code>, and each pair differed by one word. <a href="/agent-inkling-2-mini/first-edit/">Chapter 3</a></li>
<li><strong>Set <code>max_completion_tokens: 16384</code> for a thinking model.</strong> At the default 4096, inkling thought until the limit and wrote no answer. <a href="/agent-inkling-2-mini/setup/">Chapter 1</a></li>
<li><strong>Trust the diff, not the summary.</strong> After a denial, the model deleted a sentence. The answer said that everything else was unchanged, which was true, and did not name the sentence. The diff did. <a href="/agent-inkling-2-mini/steer-and-deny/">Chapter 4</a></li>
</ol>

## Use this site as your workbench

This site is itself an Accent site. The [Playground](/playground) section
holds four practice pages with planted mistakes. Every chapter runs
`accent agent` against those pages. Open two terminals in this directory:

```bash
# Terminal 1: serve the site. The browser reloads when a page changes.
accent serve --no-tls
```

```bash
# Terminal 2: run the sessions from the chapters.
accent agent "List every page under /playground. Do not edit anything."
```

Open <http://127.0.0.1:4410/playground/release-notes> and keep it open
while you run chapter 3. The page changes in the browser when you approve
the write.

## How to read a session

Run each session yourself. The dark windows are copies
of real sessions. Colours show who did what:

```agent
#! how to read a session | time | +a good result | !a bad result
$ the command that started the session
[tool] a tool call that the agent ran
[approval needed] call call_x
  the preview of the call: the tool, the page, and the diff
  -a line that the write removes
  +a line that the write adds
[approval needed] reply with: approve call_x  |  deny call_x <reason>
what you typed
The model's text.
[done]
# a note from this guide, not terminal output
…
```

A denial that you type shows in red. After each exercise, reset the
practice pages:

```bash
git restore content/03.playground
```

## About the recordings

- **Setup.** `accent` 0.30.0-rc.2, Ollama 0.40.19, `inkling-2-mini`
  (26.4B, nvfp4, thinking on by default), on an Apple Silicon Mac with 96 GB.
  The recordings were made on 2026-12-01.
- **What is real.** The tool lines, the prompts, the diffs, the replies,
  the answers and the times are copied from the recordings. The recording
  also gave a `--session-log` path and a local endpoint, which the
  transcripts leave out. A local path in an output shows as
  `/path/to/accent-ai-tutorials`.
- **What is shortened.** Each session starts with a log line about the
  content index on stderr. The transcripts leave it out. A `…` line marks
  text left out of a long diff or answer.
- **Your results will differ.** A model does not give the same answer
  twice. The times depend on your machine.

---section: stats---

<div class="stats">
<div class="stat"><b>16</b><span>real sessions with inkling-2-mini, recorded for this guide</span></div>
<div class="stat"><b>41.2 s</b><span>to find every contradiction across three pages</span></div>
<div class="stat"><b>1</b><span>prompt for six spelling fixes, with the full diff</span></div>
<div class="stat"><b>0</b><span>bytes written when stdin is <code>/dev/null</code></span></div>
</div>

---section: hero---

```agent
#! inkling-2-mini · read-only audit | 41.2 s | +0 writes
$ accent agent "Compare /playground/pricing, /playground/faq and /playground/release-notes. List every fact on which two pages disagree. For each one, quote the sentence from each page. Do not edit anything."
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
…
[done]
```
