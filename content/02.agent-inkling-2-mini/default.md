---
title: accent agent with inkling-2-mini
nav_title: accent agent with inkling-2-mini
template: guide
headline: Edit your site with inkling-2-mini. Stay in control.
highlight: inkling-2-mini
lead: A hands-on tutorial for accent agent with inkling-2-mini through Ollama. Ask before you edit, approve with care, and script the boring parts. Every session on these pages ran on this site.
guide: 1
sessions: 14
stack:
  - accent 0.29
  - Ollama
  - inkling-2-mini
menu:
  order: 2
---

## What you need

You need `accent` 0.29 or later, [Ollama](https://ollama.com), and a model
that can call tools. The examples use `inkling-2-mini`. Chapter 1 compares it
with `gemma4:31b-it-q8_0`.

## How a session works

You give `accent agent` a goal. The agent sends the goal and four tool
descriptions to the model. The model calls tools to read pages. When it
wants to write, the session stops and waits for you.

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
    else write: update_body
      Agent->>You: approval needed
      You-->>Agent: approve, deny, or new text
      Agent->>Site: write (only after approve)
    end
  end
  Agent->>You: done, with the final answer
```

The session ends when the model answers without a tool call, or when a
budget runs out. Then you look at `git diff`.

## Five rules from fourteen sessions

<ol class="rules">
<li><strong>Put the site under git before the first session.</strong> The CLI does not show what you approve. <code>git diff</code> is your preview and <code>git restore</code> is your undo.</li>
<li><strong>Ask before you edit.</strong> A read-only goal never asks for approval and finds real problems. <a href="/agent-inkling-2-mini/read-only/">Chapter 2</a></li>
<li><strong>Tell a local model not to preview.</strong> One sentence in the goal took an edit from five prompts and no write to one prompt and a correct write. <a href="/agent-inkling-2-mini/first-edit/">Chapter 3</a></li>
<li><strong>Raise <code>--max-completion-tokens</code> for a thinking model.</strong> At the default 4096, inkling once thought until the limit and answered with nothing. <a href="/agent-inkling-2-mini/setup/">Chapter 1</a></li>
<li><strong>Trust the diff, not the summary.</strong> On a page with a named section, the agent deleted the section and then wrote "nothing else was changed". <a href="/agent-inkling-2-mini/limits/">Chapter 8</a></li>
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
accent agent "List every page under /playground. Do not edit anything." --max-completion-tokens 16384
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
[approval needed] the agent waits for you
what you typed
deny call_x what you typed, when it was a denial
The model's text.
[done] the session ended
# a note from this guide, not terminal output
…
```

After each exercise, reset the practice pages:

```bash
git restore content/03.playground
```

## About the recordings

- **Setup.** `accent` 0.29.0, Ollama 0.40.18, `inkling-2-mini`
  (26.4B, nvfp4, thinking on by default), on an Apple Silicon Mac with 96 GB.
  The recordings were made on 2026-11-27.
- **What is real.** The tool lines, the prompts, the replies, the answers,
  the times, and the diffs are copied from the recordings. The recording
  also gave a `--session-log` path, which the transcripts leave out. A
  local path in an output shows as `/path/to/accent-ai-tutorials`.
- **What is shortened.** The CLI prints each final answer three times (a
  known bug, see [chapter 8](/agent-inkling-2-mini/limits)). The transcripts show it
  once. A `…` line marks text left out of a long answer.
- **Your results will differ.** A model does not give the same answer
  twice. The times depend on your machine.

---section: stats---

<div class="stats">
<div class="stat"><b>14</b><span>real sessions with inkling-2-mini, recorded for this guide</span></div>
<div class="stat"><b>40.5 s</b><span>to find every contradiction across three pages</span></div>
<div class="stat"><b>5 → 1</b><span>approval prompts for one edit, with one sentence in the goal</span></div>
<div class="stat"><b>0</b><span>bytes written when stdin is <code>/dev/null</code></span></div>
</div>

---section: hero---

```agent
#! inkling-2-mini · read-only audit | 40.5 s | +0 writes
$ accent agent "Compare /playground/pricing, /playground/faq and /playground/release-notes. List every fact on which two pages disagree. For each one, quote the sentence from each page. Do not edit anything." --max-completion-tokens 16384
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
…
No edits were made.
```
