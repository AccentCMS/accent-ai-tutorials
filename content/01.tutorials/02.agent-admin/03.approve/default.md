---
title: Approve a write
nav_title: Approve a write
template: chapter
chapter: 3
minutes: 6
lead: Before the agent writes, a dialog shows the diff and waits. Read the diff, approve it, and check the result in the page editor of the admin.
learn:
  - What the approval dialog shows
  - Why you should not press Enter when the dialog opens
  - How to check the result in the Diff view of the page
  - How to undo a write
aliases: ["/agent-admin-chat/approve/"]
---

## One goal, one dialog, one write

The release notes contain six spelling mistakes. The goal is short and
clear:

```text
Fix the spelling mistakes on /tutorials/agent-admin/playground/release-notes. Change nothing else.
```

The agent read the page at 1.6 s. The model then thought for 7 s. At
10.5 s, the dialog opened:

<figure class="shot">

![The Agent write approval dialog over the dashboard. The diff shows update_body for /tutorials/agent-admin/playground/release-notes, 6 lines removed and 6 added. Behind the dialog, the panel header shows a Review pending write button.](dialog.png)

<figcaption>The approval dialog. The status line of the panel says <i>A write is waiting for your approval.</i></figcaption>
</figure>

## Read the dialog

The box in the dialog holds the same preview as the prompt of
`accent agent` in a terminal:

```diff
update_body /tutorials/agent-admin/playground/release-notes
file: /path/to/accent-ai-tutorials/content/01.tutorials/02.agent-admin/playground/01.release-notes/default.md
lines: 6 removed, 6 added
--- now
+++ after the write
@@ -7,25 +7,25 @@
 ---
 
 Quillby 2.4 is a big release. It brings offline sync to every plan, a new
-editor toolbar, and more than thirty bug fixes. We recieved hundreds of
+editor toolbar, and more than thirty bug fixes. We received hundreds of
 requests for these features, so thank you for the feedback.
 
 ## New features
 
-- **Offline sync.** Your notes stay availible without a connection. Changes
+- **Offline sync.** Your notes stay available without a connection. Changes
…
-- On some Android tablets, the toolbar does not accomodate the screen width.
+- On some Android tablets, the toolbar does not accommodate the screen width.
   A fix is planned for 2.4.1.
```

| Part | What it tells you |
|---|---|
| `update_body /tutorials/agent-admin/playground/release-notes` | The tool and the page. `update_body` changes the text below the frontmatter |
| `file:` | The file that the write changes |
| `lines: 6 removed, 6 added` | The size of the change. Six fixes, six pairs |
| `--- now` / `+++ after the write` | A diff of the file: `-` lines go, `+` lines come |

The box is narrow. It wraps long lines and shows about 15 lines at a
time. Scroll in the box to see the rest. Check that each `-` line and its
`+` line differ only in the word that you expect.

Below the box are a field for a denial reason, and three buttons:

| Button | What it does |
|---|---|
| **Approve** | The agent writes the file, and the run goes on |
| **Deny** | Nothing is written. The model gets your reason, if you typed one ([chapter 4](/tutorials/agent-admin/steer-deny-later/)) |
| **Later** | Closes the dialog. The write waits ([chapter 4](/tutorials/agent-admin/steer-deny-later/)) |

**Esc**, or a click outside the dialog, does the same as **Later**.

> [!WARNING]
> The **Approve** button has the focus when the dialog opens. If you are
> still typing in the panel and press **Enter**, you approve a write that
> you did not read. Read the diff first, then click.

## Approve

After **Approve**, the panel showed *Write approved.* and
*Running update_body…*. The model then wrote its answer. The session
ended at 14.7 s:

```text
Fixed the spelling mistakes in `/tutorials/agent-admin/playground/release-notes`:

- recieved → received
- availible → available
- Seperate → Separate
- occured → occurred
- teh → the
- accomodate → accommodate

Everything else (headings, wording, frontmatter, structure) is unchanged.
```

The answer matches the diff: six words, and the headings stay as they
were. [Chapter 4](/tutorials/agent-admin/steer-deny-later/) fixes the headings.

## Check the result in the page editor

Open **Pages**, then **Quillby 2.4 release notes** at
`/tutorials/agent-admin/playground/release-notes` (tutorial 1 has a page
with the same title). The editor shows the page with a live preview.
Click **Diff**:

<figure class="shot">

![The page editor of the admin in Diff mode. On the left, a diff of the file against git shows recieved replaced with received. On the right, the live preview of the page shows the fixed text.](page-diff.png)

<figcaption>The Diff view compares the file with git. The preview shows the page as it is now.</figcaption>
</figure>

The Diff view shows every change since the last commit, also changes
from earlier sessions. It is the admin version of `git diff`. The public
page at <http://127.0.0.1:4410/tutorials/agent-admin/playground/release-notes> shows the change
too.

## Undo a write

The admin has no undo button for an agent write. You have two ways back:

- Change the text in the editor, and click **Save**.
- Restore the file from git:

```bash
git restore content/01.tutorials/02.agent-admin/playground
```

> [!NOTE]
> In 0.30.0-rc.3, every write of the agent opens the dialog, also a write
> to a draft page.
