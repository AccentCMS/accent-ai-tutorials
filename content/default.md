---
title: Accent agentic CMS tutorials
nav_title: Home
template: series
headline: Learn Accent from real sessions.
lead: Hands-on tutorials for the AI features of Accent CMS. Each one runs real commands against the practice pages of this site and shows what came back, the slow runs and the mistakes too.
latest_posts: 3
aliases: ["/home/"]
---

## How the tutorials work

- **Real sessions.** The dark terminal windows are copies of recorded
  sessions: the commands, the tool calls, the prompts, the answers, and the
  times.
- **Own practice pages.** Each tutorial has its own practice pages with
  planted mistakes, and every session of the tutorial runs against them.
  Break them freely: one `git restore`, named in each tutorial, resets
  them.
- **Run them yourself.** This site is an Accent site. Clone it, start
  `accent serve`, and run each session in a second terminal.
- **Dated.** Each tutorial names the versions that it was recorded with. A
  newer release or model can behave differently.

## What it costs

Tutorial 1 works with the free version of Accent, Core: `accent agent`
needs no license key. Tutorial 2 needs Core+ or higher, because the admin
and its chat panel need a license. Core+ costs $6 a month for each editor
(December 2026). See [Accent pricing](https://accentcms.dev/pricing) for
all plans. No license includes a model: the agent calls the model that
you configure. Both tutorials use a local model through Ollama, so they
need no API key for a model.

---section: intro---
A model can give a fluent account of work that it did not do. So these
tutorials teach you to check what the agent did, not what it says. The
post
[Spec-driven development with AI agents](https://accentcms.dev/blog/spec-driven-development-with-ai-agents)
on the Accent blog applies the same idea to code.
