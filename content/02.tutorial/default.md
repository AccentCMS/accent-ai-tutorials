---
title: Tutorial
template: tutorial-index
lead: Nine short chapters. Each one runs real sessions against the practice pages of this site and shows what came back.
menu:
  order: 2
---

**What you need:** `accent` 0.29 or later, [Ollama](https://ollama.com),
and a model that can call tools. The examples use `inkling-2-mini`. Chapter
1 compares it with `gemma4:31b-it-q8_0`.

**How to read it:** run each session yourself. The dark windows are copies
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
