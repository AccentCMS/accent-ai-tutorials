---
title: Your first edit
nav_title: Your first edit
template: chapter
chapter: 3
minutes: 8
lead: Before the agent writes, it shows you the diff of the write and waits. Read the diff, approve it, and check the result in git.
learn:
  - What the approval prompt shows
  - What to look for in the diff before you approve
  - How to review and undo an agent edit with git
  - What the session log keeps of each call
menu:
  order: 3
aliases: ["/agent-inkling-2-mini/first-edit/"]
---

## One goal, one prompt, one write

The release notes contain six spelling mistakes. The goal is short and
clear:

```agent
#! inkling-2-mini · spelling fix | 13.2 s | 1 prompt | +6 fixes written
$ accent agent "Fix the spelling mistakes in /playground/release-notes. Change nothing else." --max-steps 10 --max-seconds 300
[tool] get_page
[thought] 7 s
[approval needed] call call_ymqljici
  update_body /playground/release-notes
  file: /path/to/accent-ai-tutorials/content/03.playground/01.release-notes/default.md
  lines: 6 removed, 6 added
  --- now
  +++ after the write
  @@ -6,25 +6,25 @@
   ---
   
   Quillby 2.4 is a big release. It brings offline sync to every plan, a new
  -editor toolbar, and more than thirty bug fixes. We recieved hundreds of
  +editor toolbar, and more than thirty bug fixes. We received hundreds of
   requests for these features, so thank you for the feedback.
   
   ## New features
   
  -- **Offline sync.** Your notes stay availible without a connection. Changes
  +- **Offline sync.** Your notes stay available without a connection. Changes
     sync when you are back online. Offline sync works on up to 5 devices.
   - **Editor toolbar.** Format text, insert tables, and add checklists from
     one toolbar. Each button has a keyboard shortcut.
  -- **Seperate notebooks for work and home.** Move a note between notebooks
  +- **Separate notebooks for work and home.** Move a note between notebooks
     with drag and drop.
   
   ## Bug Fixes
   
  -- Fixed a crash that occured when you pasted a large image.
  -- Search now finds notes that contain teh search term in a table.
  +- Fixed a crash that occurred when you pasted a large image.
  +- Search now finds notes that contain the search term in a table.
   - The app no longer logs you out after an update.
   
   ## known issues
   
  -- On some Android tablets, the toolbar does not accomodate the screen width.
  +- On some Android tablets, the toolbar does not accommodate the screen width.
     A fix is planned for 2.4.1.
[approval needed] reply with: approve call_ymqljici  |  deny call_ymqljici <reason>
approve call_ymqljici
[tool] update_body
Fixed the spelling mistakes in `/playground/release-notes`:

- "recieved" → "received"
- "availible" → "available"
- "Seperate" → "Separate"
- "occured" → "occurred"
- "teh" → "the"
- "accomodate" → "accommodate"

Everything else — wording, headings (including the lowercase "known issues"), frontmatter, and layout — is unchanged.
[done]
```

The model read the page once, thought for 7 seconds, and sent one write.
The session stopped at the write and showed it. After the approval, the
write ran, and the model answered.

## What the prompt shows

| Line | What it tells you |
|---|---|
| `[approval needed] call <id>` | The session waits for you. The ID names this call |
| `update_body /tutorials/agent-shell/playground/release-notes` | The tool and the page |
| `file:` | The file that the write changes |
| `lines: 6 removed, 6 added` | The size of the change. Look here first |
| `--- now` / `+++ after the write` | A diff of the file: `-` lines go, `+` lines come |
| `[approval needed] reply with:` | Your three replies (see [chapter 4](/tutorials/agent-shell/steer-and-deny)) |

The agent makes the diff from the call itself, so the diff shows what the
write does, not what the model says it does. If the file changes while you
decide, the agent makes the diff again before the write. When the new diff
is not the one that you approved, the call does not run.

Before you approve, check three things:

- **The size.** Six spelling mistakes, so six lines. A large number for a
  small goal means that the model rewrote more than you asked.
- **Each `-` and `+` pair.** Here, each pair differs by one word.
- **What stays.** The model left the two headings alone. "Bug Fixes" and
  "known issues" are a matter of case, not spelling, and the goal said
  "change nothing else".

## Review the edit

The prompt showed the change before the write. Git shows it after the
write, together with all other writes of the session. Look at the words,
not the lines:

```bash
git diff --word-diff content/01.tutorials/01.agent-shell/playground
```

```worddiff
Quillby 2.4 is a big release. It brings offline sync to every plan, a new
editor toolbar, and more than thirty bug fixes. We [-recieved-]{+received+} hundreds of
…
- **Offline sync.** Your notes stay [-availible-]{+available+} without a connection. Changes
…
- [-**Seperate-]{+**Separate+} notebooks for work and home.** Move a note between notebooks
…
- Fixed a crash that [-occured-]{+occurred+} when you pasted a large image.
- Search now finds notes that contain [-teh-]{+the+} search term in a table.
…
- On some Android tablets, the toolbar does not [-accomodate-]{+accommodate+} the screen width.
```

Six words changed. The plain `git diff` has the same six lines as the
prompt, and nothing else.

## What the log keeps

Each session appends each call to its session log, with the arguments and
the result. The last two lines of the default log are this session:

```bash
jq -c 'select(.call) | {tool: .call.name, url: .call.arguments.url, denied: .message.content}' .agent-session.jsonl | tail -2
```

```text
{"tool":"get_page","url":"/tutorials/agent-shell/playground/release-notes","denied":null}
{"tool":"update_body","url":"/tutorials/agent-shell/playground/release-notes","denied":null}
```

A call that you deny is in the log too, with your reason in `denied`
(see [chapter 4](/tutorials/agent-shell/steer-and-deny)). [Chapter 5](/tutorials/agent-shell/budgets)
gives each task its own log.

## Keep it or undo it

```bash
git commit -am "Fix the spelling in the 2.4 release notes"   # keep
git restore content/01.tutorials/01.agent-shell/playground                            # undo
```

If you ran `accent serve` in a second terminal, the release notes page in
the browser changed when you approved. It changes back when you restore.
