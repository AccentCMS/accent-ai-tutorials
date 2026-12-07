---
title: Two tutorials for the Accent agent
template: post
date: 2026-12-06
lead: Accent 0.30 adds a content agent that reads your pages, proposes edits, and writes only after you approve them. Two tutorials show it at work, in the shell and in the admin.
image: /theme/assets/img/social/blog-two-tutorials.png
meta:
  "og:image:width": 1200
  "og:image:height": 630
  "og:image:alt": "Two tutorials for the Accent agent: a terminal with a recorded session of accent agent, and the approval dialog of the admin chat."
  "twitter:image:alt": "Two tutorials for the Accent agent: a terminal with a recorded session of accent agent, and the approval dialog of the admin chat."
---

Accent 0.30 adds a content agent. A model reads your pages through a small
set of tools, proposes each change as a diff, and writes only after you
approve it. We wanted to show what that is like in practice, with a model
that runs on a laptop, and without cutting out the slow runs and the
mistakes. So each tutorial on this site is built from recorded sessions:
the goals, the diffs, the answers and the times are what came back. We
recorded them with the release candidate 0.30.0-rc.3.

## Tutorial 1: accent agent in the shell

[Tutorial 1](/tutorials/agent-shell/) runs `accent agent` in a terminal,
with `inkling-2-mini` through Ollama. You ask before you edit, read each
diff before you approve it, steer and deny, set budgets, and script the
agent for jobs that repeat. It has nine chapters and 45 recorded sessions.
The agent in the shell needs no license key.

## Tutorial 2: accent agent in the admin chat

[Tutorial 2](/tutorials/agent-admin/) does the same work in the browser.
With a Core+ license, the admin has a chat panel. You give a goal, and each
write opens a dialog with the diff. You approve it, deny it with a reason,
or put it off with **Later**. Each approved write adds a line to the audit
log. It has six chapters and 13 recorded sessions.

## Three rules from the recordings

- **Read the diff, not the reply.** After a denial, the model sent the
  same diff again. Its final answer said that the first diff had kept a
  price, which it had removed.
- **Give the full goal.** Name the page and the fact. A short reply after
  the end of a session starts a new run that does not know the old one.
- **Keep git as your undo.** Each practice page comes back with one
  `git restore`.

## Run them yourself

This site is an Accent site. Clone the
[repository](https://github.com/AccentCMS/accent-ai-tutorials), start
`accent serve`, and run each session in a second terminal. A model gives a
different answer each time, so your sessions will not match ours. That is
part of what the tutorials show.
