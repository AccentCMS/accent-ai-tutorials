---
title: Write goals that work
nav_title: Write goals that work
template: chapter
chapter: 6
minutes: 10
lead: The goal is the only instruction that the model receives from you. Four parts make a goal that a small local model follows on the first try.
learn:
  - The four parts of a good goal
  - Every goal in this guide, and what it gave
  - A one-answer goal that finished in 8 seconds
  - How to check a frontmatter edit at the prompt
menu:
  order: 6
aliases: ["/agent-inkling-2-mini/goals/"]
---

## Four parts

| Part | Example | Why |
|---|---|---|
| **Target** | `/tutorials/agent-shell/playground/release-notes` | The model reads one page instead of the site. |
| **Change** | "Fix the spelling mistakes" | One kind of change for each session. |
| **Limit** | "Change nothing else." / "Do not edit anything." | The model reports what it left alone, and why. |
| **Answer** | "Answer with the sentence only." / "Quote the sentence from each page." | An answer that you can check or use in a script. |

## Every goal in this guide

| Goal (shortened) | Time | Prompts | Result |
|---|---|---|---|
| List every page, with the word count… (`--max-completion-tokens 1024`) | 16.3 s | 0 | **No answer**, exit code 3: the model thought until the limit |
| The same, with the limit of 16384 from the config | 77.8 s | 0 | Full list; the word counts are estimates, which the model marked with ~ |
| Compare three pages, quote each disagreement | 57.0 s | 0 | All 3 contradictions, quoted exactly |
| Fix the spelling. Change nothing else. | 18.6 s | 1 | 6 correct fixes |
| Make the headings consistent | 20.8 s | 2 | Title case, after one steering message. In 2 of 5 runs, the model asked which case |
| Rewrite the first paragraph to be more exciting | 38.0 s | 2 | Calm version, after one denial with a reason; a sentence deleted that the answer did not name |
| Change the price of the Pro plan | 9.6 s | 1 | One question for the price, then the price that you gave. In 3 of 4 runs, the question was the final answer, and nothing was written |
| Fix every page under /tutorials/agent-shell/playground (`--max-steps 3`) | 26.9 s | 0 | No writes; a correct summary; exit code 5 |
| Compare three pages, resumed after a kill | 62.1 s | 0 | Full answer with no new page reads |
| Suggest a better lead, sentence only | 8.3 s | 0 | One sentence, ready to use after a fact check |
| Write a better lead | 10.5 s | 1 | The `lead` field, one sentence |
| Set the frontmatter field lead to a better lead | 8.8 s | 1 | The `lead` field, one sentence |
| Make the FAQ agree with the pricing page | 56.1 s | 1 | 3 correct facts; "$80 per year" left as it was |

The worst result came from a completion limit that was too small, not
from the goal. The price goal lacked a fact. The model asked for it, but
mostly in its final answer, which ends the session. The best results came
from goals that named the page, the change and the form of the answer.

## Ask for an answer that you can use

One of the fastest sessions in this guide asks for one sentence and
nothing else:

```agent
#! inkling-2-mini · one answer | 8.3 s | 1 read | +ready to use
$ accent agent "Suggest a better lead for /tutorials/agent-shell/playground/release-notes: one sentence of at most 20 words that names the three main changes. Answer with the sentence only. Do not edit anything." --max-steps 4 --max-seconds 200
[tool] get_page
[thought] 5 s
Quillby 2.4 adds offline sync on every plan, a new editor toolbar, and separate work-and-home notebooks.
[done]
```

The sentence is ready to use, but check its facts first. The model read
only the release notes. Here the three changes are the three items under
"New features", and the pricing page agrees that every plan has offline
sync. Another run could pick other "main changes": the first paragraph
of the release notes names the bug fixes instead of the notebooks.

The sentence can get into the page in two ways. The agent can write it
with `update_frontmatter`, after your approval (next section). Or a script
writes it with `accent content update-frontmatter`
([chapter 7](/tutorials/agent-shell/scripting) connects the two with a pipe).

## Check the field at the prompt

"Lead" has two meanings: the frontmatter field `lead`, and the first
paragraph of the body. `get_page` gives each frontmatter field of the
page, so the model saw `lead: What changed in Quillby 2.4.` and chose the
field:

```agent
#! inkling-2-mini · a lead with no field name | 10.5 s | 1 prompt | +lead field written
$ accent agent "Write a better lead for /tutorials/agent-shell/playground/release-notes: one sentence of at most 20 words that names the three main changes. Change nothing else." --max-steps 6 --max-seconds 300
[tool] get_page
[approval needed] call call_kxpgyu3o
  update_frontmatter /tutorials/agent-shell/playground/release-notes
  file: /path/to/accent-ai-tutorials/content/01.tutorials/01.agent-shell/playground/01.release-notes/default.md
  set lead: What changed in Quillby 2.4. -> Quillby 2.4 adds offline sync on every plan, a new editor toolbar, and separate work and home notebooks.
  lines: 1 removed, 1 added
  --- now
  +++ after the write
  @@ -2,7 +2,7 @@
   title: Quillby 2.4 release notes
   date: 2026-11-02
   author: Release team
  -lead: What changed in Quillby 2.4.
  +lead: Quillby 2.4 adds offline sync on every plan, a new editor toolbar, and separate work and home notebooks.
   noindex: true
   aliases: ["/playground/release-notes/"]
   ---
[approval needed] reply with: approve call_kxpgyu3o  |  deny call_kxpgyu3o <reason>
approve call_kxpgyu3o
[tool] update_frontmatter
Done. The new lead is:

> Quillby 2.4 adds offline sync on every plan, a new editor toolbar, and separate work and home notebooks.

It's one sentence of 18 words and names the three main changes (offline sync, editor toolbar, separate work/home notebooks). No other fields or body text were changed.
[done]
```

A prompt for `update_frontmatter` has one more line than a body edit:
`set`, with the field, the old value and the new value. Read that line
first. It names the field that changes. The diff below it shows that the
rest of the file stays as it is. A call that names `update_body`, with the first
paragraph in its diff, would be the other meaning of "lead". Deny it, and
name the field in the reason.

To leave the model no choice, name the field in the goal: "Set the
frontmatter field lead of /tutorials/agent-shell/playground/release-notes to …". The recording
of that goal gave the same call, with a different sentence, in 8.8
seconds.

## Checklist

- [ ] One page, or a short list of named pages.
- [ ] One kind of change.
- [ ] "Change nothing else", or "Do not edit anything".
- [ ] The form of the answer.
- [ ] For a frontmatter change, the name of the field.
- [ ] Only numbers that a tool can supply. On this site, no tool returns a
      word count, so the model estimated the counts.
