---
title: accent agent in the admin chat
nav_title: accent agent in the admin chat
template: guide
headline: Edit your site from the admin chat. Approve each write.
highlight: admin chat
lead: A hands-on tutorial for the agent chat panel of the Accent admin, with a Core+ license and inkling-2-mini through Ollama. Give a goal in the browser, read each diff in a dialog, and find every write in the audit log. Every session on these pages ran on this site.
guide: 2
sessions: 13
stack:
  - accent 0.30
  - Core+ license
  - Ollama
  - inkling-2-mini
aliases: ["/agent-admin-chat/"]
image: /theme/assets/img/social/agent-admin.png
meta:
  "og:image:width": 1200
  "og:image:height": 630
  "og:image:alt": "Tutorial 2: accent agent in the admin chat. The Agent write approval dialog shows the diff of a spelling fix, and the buttons Later, Deny and Approve."
  "twitter:image:alt": "Tutorial 2: accent agent in the admin chat. The Agent write approval dialog shows the diff of a spelling fix, and the buttons Later, Deny and Approve."
---

## What you need

- `accent` 0.30 or later. The recordings used `0.30.0-rc.3`.
- A license key for **Core+** or higher
  ([pricing](https://accentcms.dev/pricing)). Without a key, the admin does
  not start. [Chapter 1](/tutorials/agent-admin/unlock/) shows what you see.
- Ollama and `inkling-2-mini`, set up as in
  [chapter 1 of tutorial 1](/tutorials/agent-shell/setup/). The `agent:`
  block in `config.yaml` is already correct for it.

You do not need tutorial 1 to follow this one. It helps: the admin chat
runs the same agent with the same tools, and tutorial 1 explains the
model in more detail.

## How the chat panel works

You sign in to the admin, open the chat panel, and type a goal. The server
runs `accent agent` for you. Reads run at once. Each write stops in a
dialog that shows the diff, until you approve it, deny it, or put it off.

```mermaid
sequenceDiagram
  participant You as You (browser)
  participant Admin as Admin chat panel
  participant Model as Model (Ollama)
  participant Site as content/
  You->>Admin: goal
  loop until the model answers without a tool call
    Admin->>Model: messages and tool list
    Model-->>Admin: tool call
    alt read: list_pages, get_page, get_computed
      Admin->>Site: read
      Site-->>Admin: page data
    else question: ask_user
      Admin->>You: the question, in the panel
      You-->>Admin: your answer, in the same box
    else write: update_body, update_frontmatter
      Admin->>You: Agent write approval, with the diff
      You-->>Admin: Approve, Deny with a reason, or Later
      Admin->>Site: write (only after Approve)
    end
  end
  Admin->>You: the final answer, then "Session ended"
```

Each approved write adds one line to the audit log. The session log keeps
every turn of the model.

## Five rules from thirteen sessions

<ol class="rules">
<li><strong>Read the diff, not the reply.</strong> After a denial, the model sent the same diff again. Its final answer said that the first diff had kept the yearly price. It had not. <a href="/tutorials/agent-admin/steer-deny-later/">Chapter 4</a></li>
<li><strong>Do not press Enter when the dialog opens.</strong> The Approve button has the focus. Read the diff first, then click. <a href="/tutorials/agent-admin/approve/">Chapter 3</a></li>
<li><strong>After "Session ended", write a full goal.</strong> The panel keeps the old messages on the screen, but the next message starts a new run that does not know them. A reply of one line made the model read eight pages and then ask what to do. <a href="/tutorials/agent-admin/steer-deny-later/">Chapter 4</a></li>
<li><strong>Use Later when you need time.</strong> The run waits. A dot on the Agent chat button shows on every admin screen, and <em>Review pending write</em> opens the same dialog again. <a href="/tutorials/agent-admin/steer-deny-later/">Chapter 4</a></li>
<li><strong>Check the result in the Diff view of the page.</strong> The page editor shows the change against git, next to a live preview. <code>git restore</code> is still your undo. <a href="/tutorials/agent-admin/approve/">Chapter 3</a></li>
</ol>

## Use this site as your workbench

This site is itself an Accent site. The [Playground](/tutorials/agent-admin/playground) section
holds four practice pages with planted mistakes. Every chapter runs the
admin chat against those pages. After each exercise, reset them:

```bash
git restore content/01.tutorials/02.agent-admin/playground
```

## About the recordings

- **Setup.** `accent` 0.30.0-rc.3 with `accent serve --no-tls`, Ollama
  0.40.19 and `inkling-2-mini`, on the same Mac as tutorial 1. The model
  was loaded into memory before the first session, so no time on these
  pages includes the load. Chrome, 1280 × 800 pixels (the dashboard
  1280 × 880). The recordings were made on 2026-12-06.
- **License.** The recordings ran with a Pro key. Core+ unlocks the same
  admin and the same chat panel. Only the roles in
  [chapter 5](/tutorials/agent-admin/records/) need a Standard or Pro key.
- **What is real.** The screenshots, the goals, the questions, the diffs,
  the answers and the times come from the recordings. A script clicked
  the buttons. Each time on these pages counts from the click on **Send**.
- **What is changed.** The dialog shows the full path of the file. The
  screenshots show `/path/to/accent-ai-tutorials` in its place, as in
  tutorial 1.
- **Another model.** [Chapter 6](/tutorials/agent-admin/other-model/) ran
  the sessions again with `qwen4:35b-a3b` and Ollama 0.40.21, on
  2026-12-08.
- **Your results will differ.** A model does not give the same answer
  twice. The times depend on your machine.

---section: stats---

<div class="stats">
<div class="stat"><b>13</b><span>real sessions in the admin chat with inkling-2-mini, recorded for this guide</span></div>
<div class="stat"><b>33.6 s</b><span>for a write, a denial with a reason, and the corrected write</span></div>
<div class="stat"><b>10</b><span>approved writes, and 10 lines in the audit log</span></div>
<div class="stat"><b>0</b><span>lines in the audit log for a denied write</span></div>
</div>

---section: hero---

<figure class="shot shot--hero">

![The Agent write approval dialog. It shows the diff of six spelling fixes, a field for a denial reason, and the buttons Later, Deny and Approve.](approval-dialog.png)

<figcaption>A real approval dialog: six spelling fixes on the release notes, before the write.</figcaption>
</figure>
