---
title: Limits and cheat sheet
nav_title: Limits and cheat sheet
template: chapter
chapter: 7
minutes: 4
lead: What the admin chat of 0.30.0-rc.3 cannot do, and everything from the six chapters on one page.
learn:
  - The limits that the recordings hit
  - The setup, the controls and the files in short
aliases: ["/agent-admin-chat/cheat-sheet/"]
---

## Limits

The recordings of this guide hit these limits of the admin chat in
`0.30.0-rc.3`:

| Limit | What to do |
|---|---|
| Each run has fixed limits: 25 steps, 200,000 tokens, 15 minutes. The panel has no flags | Give a smaller goal. For a long job, use `accent agent` in a terminal, where you set the limits |
| One run at a time for each sign-in. A message during a run is a steer, not a new goal | Wait for *Session ended* before you give the next goal |
| A steer reaches the model at its next turn. The turn that is running does not see it, and while a write waits in the dialog, the steer waits too | To change a pending write, deny it, with the change in the reason |
| A move to another admin screen clears the transcript. The pending write, a question and the final answer come back | Stay on one screen while the run goes on, or read the session log |
| The preview in the dialog is plain text. It wraps long lines and shows about 15 lines | Scroll in the box. For a large change, check the Diff view of the page after the write |
| The panel shows *Write denied.* without your reason | The session log keeps the reason |
| The panel shows the Markdown of an answer as plain text | Read `**3 notebooks**` as **3 notebooks** |
| A question can come as the final answer. Your reply then starts a new run that does not know the old one | Write the full goal again, with the page and the fact |
| The text of the model can be wrong about its own diffs. After a denial, it sent the same diff again, and its final answer described the first diff wrongly | Compare each new diff with the one before it |
| With `qwen4:35b-a3b`, the first write to each page removed the blank line after the frontmatter, and no answer named it | Compare the `lines:` count in the dialog with the change that you expect ([chapter 6](/tutorials/agent-admin/other-model/)) |
| With Core+, the admin runs only on `accent serve`. Roles need `--production` and a Standard or Pro key | Use git as your record and your undo |
| The session logs go to the temp folder of the system | Copy a log that you want to keep |

## Setup

```bash
export ACCENTCMS_LICENSE='<your license key>'          # Core+ or higher
export ACCENT_ADMIN_TOKEN="$(openssl rand -base64 32)"  # the sign-in token
accent serve --no-tls
```

```yaml
# config.yaml
agent:
  enabled: true                       # shows the chat panel
  llm:
    provider: openai                  # Ollama, not "ollama"
    endpoint: http://127.0.0.1:11434  # no /v1
    model: inkling-2-mini
    max_completion_tokens: 16384      # for a thinking model
```

Sign in at <http://127.0.0.1:4410/_admin/login> with the token. The
sign-in lasts 8 hours.

## Controls

| Control | What it does |
|---|---|
| **Agent chat** (top bar), **Open agent chat** (dashboard) | Opens and closes the panel |
| **Enter** | Sends: a goal when no run is on, a steer during a run, an answer to a question |
| **Shift+Enter** | A new line in the box |
| **Esc** | With a dialog open, the same as **Later**. Else it closes the panel, when the focus is in the panel |
| **Approve** | Writes, and the run goes on. Has the focus when the dialog opens |
| **Deny** | Writes nothing. The model gets the text of **Denial reason** |
| **Later** | Closes the dialog. The write waits |
| **Review pending write** | Opens the waiting dialog again |
| dot on **Agent chat** | A write or a question waits for you |

## Status line

| Status | Your next message is |
|---|---|
| *Session running.* | a steer |
| *A write is waiting for your approval.* | a steer. Decide in the dialog first |
| *Waiting for your answer — reply below.* | the answer to the question |
| *Session ended — send a message to start a new one.* | a new goal, with no memory of the old run |

## Goals that worked

```text
Compare /tutorials/agent-admin/playground/faq with /tutorials/agent-admin/playground/pricing. List every fact on the FAQ page that disagrees with the pricing page. Do not edit anything.
Fix the spelling mistakes on /tutorials/agent-admin/playground/release-notes. Change nothing else.
Make /tutorials/agent-admin/playground/faq agree with /tutorials/agent-admin/playground/pricing. The pricing page is correct.
Use sentence case for every heading on /tutorials/agent-admin/playground/release-notes.
Change the price of the Pro plan on /tutorials/agent-admin/playground/pricing. Change nothing else.
```

## Files

| File | What it keeps |
|---|---|
| `content/.admin/audit.log` | One line for each write: who, which page, when |
| `${TMPDIR:-/tmp}/.agent-sessions/session-*.jsonl` | One file for each run: each turn, tool call, result and denial reason |
| `git diff` | The change itself. Also the **Diff** view of each page in the admin |

## Reset the practice pages

```bash
git restore content/01.tutorials/02.agent-admin/playground
```
