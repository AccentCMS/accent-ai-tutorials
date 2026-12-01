---
title: Known limits in 0.30
nav_title: Known limits
template: chapter
chapter: 8
minutes: 10
lead: 0.30 fixed the problems that the first recordings of this guide hit. Three limits remain. Each one has a symptom that you can see and a way to work around it.
learn:
  - What 0.30 fixed, and the edit on a page with a named section
  - The limits that remain, with what you see and what to do
menu:
  order: 8
---

## Fixed in 0.30

The first recordings of this guide used 0.29. These problems are gone:

| In 0.29 | In 0.30 |
|---|---|
| An edit deleted the named sections of a page | `get_page` gives the whole body with each `---section:` marker, and the model keeps them |
| An approved dry run wrote nothing | `update_body` has no dry run. The prompt shows the diff, and an approval writes |
| The prompt showed only a call ID, and the log had no denied call | The prompt shows the diff. The log keeps each denied call with its reason |
| The agent could not change frontmatter | The `update_frontmatter` tool, with approval |
| A thinking model could end with an empty answer | A `[No answer: …]` note, and `max_completion_tokens` in the config |
| Each edit removed the blank line after the frontmatter | The blank line stays |
| The final answer printed three times | Once, on stdout |

### The named section, again

<!-- Bug b498, fixed in 0.30 -->

The team page in the playground has a `contact` section. Open
[/playground/team](/playground/team) before you run this. The section has a
dashed frame on the page. In 0.29, this goal deleted the section:

```agent
#! inkling-2-mini · one sentence on a page with a section | 9.7 s | 1 prompt | +section kept
$ accent agent "Add one sentence to the first paragraph of /playground/team: we answer in English, German and Portuguese. Change nothing else." --max-steps 8 --max-seconds 300
[tool] get_page
[approval needed] call call_rgzjp6jf
  update_body /playground/team
  file: /path/to/accent-ai-tutorials/content/03.playground/04.team/default.md
  lines: 1 removed, 1 added
  --- now
  +++ after the write
  @@ -4,7 +4,7 @@
   ---
   
   Quillby is built by a team of six in Zurich and Lisbon. We answer every
  -support email ourselves.
  +support email ourselves. We answer in English, German and Portuguese.
   
   ---section: contact---
   ## Contact us
[approval needed] reply with: approve call_rgzjp6jf  |  deny call_rgzjp6jf <reason>
approve call_rgzjp6jf
[tool] update_body
[tool] get_page
Done. The first paragraph of `/playground/team` now reads:

> Quillby is built by a team of six in Zurich and Lisbon. We answer every support email ourselves. We answer in English, German and Portuguese.

Nothing else on the page was changed — the named `---section: contact---` section and its content are untouched.
[done]
```

One line changed, and the marker is still in the context of the diff. This
time "nothing else was changed" is true, and the diff shows it.

## 1. The model cannot ask you a question

**You see:** the model guesses when the goal is unclear. The admin chat
panel gives the model an `ask_user` tool. The CLI does not. **Do:** put
the decision in the goal, or steer at the first prompt, as in the heading
example of [chapter 4](/agent-inkling-2-mini/steer-and-deny).

## 2. A note on stdout looks like an answer

**You see:** `[No answer: …]` where a script expected the answer, and the
exit code is 0. **Do:** check the text before you use it. The `case` in
[chapter 7](/agent-inkling-2-mini/scripting) stops an empty answer or a note.

## 3. A thinking model is silent while it thinks

**You see:** a pause with no output before a tool call or an answer. The
stream carries the text of the model, not its thinking. In the
recordings, `inkling-2-mini` was silent for up to 72 seconds before an
answer, and `gemma4` for up to 186 seconds. **Do:** wait, or stop the
session with Ctrl-C and give a smaller goal.

## The pattern behind the list

Every limit on this page has the same answer: the agent proposes, the diff
shows, git decides. Run each write session on a clean working tree, read
the diff at the prompt and again in git, and commit only what you read.
