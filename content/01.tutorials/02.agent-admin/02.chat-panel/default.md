---
title: The chat panel
nav_title: The chat panel
template: chapter
chapter: 2
minutes: 5
lead: Start with a goal that only reads. The panel shows what the agent does while it works, and gives the answer at the end. Nothing asks for approval.
learn:
  - How to open the panel and start a session
  - What the thinking counter and the tool lines tell you
  - How the final answer and the end of a session look
  - What the panel does not show
aliases: ["/agent-admin-chat/chat-panel/"]
---

## Open the panel

Click **Agent chat** in the top bar. The button is on every admin screen.
On the dashboard, **Open agent chat** does the same. The panel opens on
the right side. **Esc** or **×** closes it.

The box at the bottom says what to do: *Describe a goal to start a
session. Later messages steer the run.* **Enter** sends. **Shift+Enter**
starts a new line.

## A goal that only reads

Start with the same kind of goal as tutorial 1: compare two pages, and
change nothing.

```text
Compare /tutorials/agent-admin/playground/faq with /tutorials/agent-admin/playground/pricing. List every fact on the
FAQ page that disagrees with the pricing page. Do not edit anything.
```

The panel shows each step as it happens:

<figure class="shot shot--panel">

![The chat panel during a session. Below the goal are the lines Thought for 0 s, Running get_page twice, and Thinking … 2 s. The status line says Session running.](thinking.png)

<figcaption>After 3.6 s: the agent read both pages, and the model thinks.</figcaption>
</figure>

| Time | In the panel | What happened |
|---|---|---|
| 0.3 s | your goal, and *Session running.* | The server started the run |
| 0.3 s | *Thinking … 0 s* | The model chose its first tools |
| 1.1 s | *Thought for 0 s*, then *Running get_page…* (two times) | The agent read the FAQ page and the pricing page |
| 1.4 s | *Thinking … 0 s*, *… 1 s*, up to *Thought for 5 s* | The model compared the pages |
| 6.6 s | the answer, word by word | The model wrote its answer |
| 10.5 s | the answer with a green border, and *Session ended — send a message to start a new one.* | The run ended |

The session ended after 10.5 s. The model found the three facts that disagree.
This is the answer as the panel showed it, with the Markdown as plain
text:

```text
Here's the comparison. The FAQ and pricing pages are consistent on most points, but three facts disagree:

**1. Number of notebooks on the Free plan**
- FAQ: "The Free plan includes 5 notebooks."
- Pricing: Free includes **3 notebooks**.

**2. Pro monthly price**
- FAQ: "Pro costs $8 per month, or $80 per year."
- Pricing: "**Pro: $6 per month**" (no yearly price stated, so the $80/year figure can't be verified or refuted).

**3. Pro device limit**
- FAQ: "Offline sync works on up to **3 devices** on the Pro plan."
- Pricing: Pro includes "Up to **5 devices**" (with offline sync listed as included).

Facts that agree (no conflict):
…
No edits were made.
```

It also listed the facts that agree, so that you can see what it checked.

<figure class="shot shot--panel">

![The end of the session in the panel. The answer has a green border. Below it, the status line says Session ended — send a message to start a new one.](answer.png)

<figcaption>The final answer has a green border. The panel shows the Markdown of the answer as plain text.</figcaption>
</figure>

## What the lines mean

| Line in the panel | Meaning |
|---|---|
| *Thinking … 5 s* | The model thinks. The counter goes up each second |
| *Thought for 5 s* | The thinking ended after 5 s |
| *Running get_page…* | The agent runs a tool. Reads run at once |
| grey bubble | Text of the model, while it streams |
| green border | The final answer. The run has ended |
| blue border | A question of the model ([chapter 4](/tutorials/agent-admin/steer-deny-later/)) |
| *Write approved.*, *Write denied.* | Your decision on a write ([chapter 3](/tutorials/agent-admin/approve/)) |

The status line above the box tells you what the run waits for:
*Session running.*, *A write is waiting for your approval.*,
*Waiting for your answer — reply below.*, or *Session ended — send a
message to start a new one.*

## What the panel does not show

- **The text of the thinking.** You see only the time.
- **The tool results.** You see *Running get_page…*, but not which page
  or what came back. The session log has both
  ([chapter 5](/tutorials/agent-admin/records/)).
- **Flags.** The panel has no `--max-steps` or `--max-seconds`. Each run
  has fixed limits ([chapter 6](/tutorials/agent-admin/cheat-sheet/)).

> [!TIP]
> A goal that only reads never opens a dialog. Use one first, then give
> the edit as a second goal with the facts from the answer.
