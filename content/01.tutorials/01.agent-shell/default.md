---
title: accent agent in the shell
nav_title: accent agent in the shell
template: guide
headline: Edit your site from the shell. Stay in control.
highlight: shell
lead: A hands-on tutorial for accent agent with inkling-2-mini through Ollama. Ask before you edit, read each diff before you approve it, and script the boring parts. Every session on these pages ran on this site.
guide: 1
sessions: 45
stack:
  - accent 0.30
  - Ollama
  - inkling-2-mini
aliases: ["/agent-inkling-2-mini/"]
image: /theme/assets/img/social/agent-shell.png
meta:
  "og:image:width": 1200
  "og:image:height": 630
  "og:image:alt": "Tutorial 1: accent agent in the shell. A terminal shows a recorded session: the agent asks to approve a spelling fix, and the reply approves it."
  "twitter:image:alt": "Tutorial 1: accent agent in the shell. A terminal shows a recorded session: the agent asks to approve a spelling fix, and the reply approves it."
---

## What you need

You need `accent` 0.30 or later, [Ollama](https://ollama.com), and a model
that can call tools. The examples use `inkling-2-mini`. Chapter 1 compares it
with `gemma4:31b-it-q8_0`, and chapter 9 runs the tutorial again with
`qwen4:35b-a3b`. The free version of Accent, Core, is enough:
`accent agent` needs no license key
([pricing](https://accentcms.dev/pricing)).

## How a session works

You give `accent agent` a goal. The agent sends the goal and six tool
descriptions to the model. The model calls tools to read pages. When it
needs a fact from you, it asks. When it wants to write, the session shows
you the diff of the write and waits.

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
    else question: ask_user
      Agent->>You: the question
      You-->>Agent: one line, the answer
    else write: update_body, update_frontmatter
      Agent->>You: approval needed, with the diff
      You-->>Agent: approve, deny, or new text
      Agent->>Site: write (only after approve)
    end
  end
  Agent->>You: the final answer, then done
```

The session ends when the model answers without a tool call, or when a
budget runs out. The exit code tells which. Then you look at `git diff`.

## Five rules from forty-five sessions

<ol class="rules">
<li><strong>Put the site under git before the first session.</strong> The prompt shows each write, but <code>git diff</code> shows the whole session in one place, and <code>git restore</code> is your undo.</li>
<li><strong>Ask before you edit.</strong> A read-only goal never asks for approval and finds real problems. <a href="/tutorials/agent-shell/read-only/">Chapter 2</a></li>
<li><strong>Read the diff at the prompt.</strong> The prompt shows each write before it happens. For six spelling fixes it said <code>6 removed, 6 added</code>, and each pair differed by one word. <a href="/tutorials/agent-shell/first-edit/">Chapter 3</a></li>
<li><strong>Set <code>max_completion_tokens: 16384</code> for a thinking model.</strong> In 4 of 10 runs of one goal, the last turn of inkling needed more than the default limit of 4,096 tokens. At the limit, the session ends with no answer (exit code 3) or with an answer that stops in the middle (exit code 4). <a href="/tutorials/agent-shell/setup/">Chapter 1</a></li>
<li><strong>Trust the diff, not the summary.</strong> After a denial, the model deleted the first sentence of a paragraph and joined the paragraph into one line. The answer quoted the new paragraph and named a typo that it fixed, but it named neither of these changes. The diff did. <a href="/tutorials/agent-shell/steer-and-deny/">Chapter 4</a></li>
</ol>

## Use this site as your workbench

This site is itself an Accent site. The [Playground](/tutorials/agent-shell/playground) section
holds four practice pages with planted mistakes. Every chapter runs
`accent agent` against those pages. Open two terminals in this directory:

```bash
# Terminal 1: serve the site. The browser reloads when a page changes.
accent serve --no-tls
```

```bash
# Terminal 2: run the sessions from the chapters.
accent agent "List every page under /tutorials/agent-shell/playground. Do not edit anything."
```

Open <http://127.0.0.1:4410/tutorials/agent-shell/playground/release-notes> and keep it open
while you run chapter 3. The page changes in the browser when you approve
the write.

## How to read a session

Run each session yourself. The dark windows are copies
of real sessions. Colours show who did what:

```agent
#! how to read a session | time | +a good result | !a bad result
$ the command that started the session
[tool] a tool call that the agent ran
[thought] 26 s, the time that the model thought
[question] a question of the model
[question] reply with one line
your answer
[approval needed] call call_x
  the preview of the call: the tool, the page, and the diff
  -a line that the write removes
  +a line that the write adds
[approval needed] reply with: approve call_x  |  deny call_x <reason>
what you typed
The model's text.
[note] a note of the agent, when a limit stopped the model
[done]
# a note from this guide, not terminal output
…
```

A denial that you type shows in red. The recordings ran with stderr in a
file, so they have a `[thought]` line after each thinking. In a terminal,
you see a `[thinking] 18 s` counter instead, which goes away when the
model writes. After each exercise, reset the practice pages:

```bash
git restore content/01.tutorials/01.agent-shell/playground
```

## About the recordings

- **Setup.** `accent` 0.30.0-rc.3, Ollama 0.40.19, `inkling-2-mini`
  (26.4B, nvfp4, thinking on by default), on an Apple Silicon Mac with 96 GB.
  The recordings were made on 2026-12-06.
- **What is real.** The tool lines, the prompts, the diffs, the replies,
  the answers and the times are copied from the recordings. The recording
  also gave a `--session-log` path and a local endpoint, which the
  transcripts leave out. A local path in an output shows as
  `/path/to/accent-ai-tutorials`.
- **What is shortened.** Each session starts with a log line about the
  content index on stderr. The transcripts leave it out, and also each
  `[thought]` line of less than 5 seconds. A `…` line marks text left out
  of a long diff or answer.
- **Your results will differ.** A model does not give the same answer
  twice. The times depend on your machine.

---section: stats---

<div class="stats">
<div class="stat"><b>45</b><span>real sessions with inkling-2-mini, recorded for this guide</span></div>
<div class="stat"><b>57.0 s</b><span>to find every contradiction across three pages</span></div>
<div class="stat"><b>1</b><span>prompt for six spelling fixes, with the full diff</span></div>
<div class="stat"><b>0</b><span>bytes written when stdin is <code>/dev/null</code></span></div>
</div>

---section: hero---

```agent
#! inkling-2-mini · read-only audit | 57.0 s | +0 writes
$ accent agent "Compare /tutorials/agent-shell/playground/pricing, /tutorials/agent-shell/playground/faq and /tutorials/agent-shell/playground/release-notes. List every fact on which two pages disagree. For each one, quote the sentence from each page. Do not edit anything."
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
…
[done]
```
