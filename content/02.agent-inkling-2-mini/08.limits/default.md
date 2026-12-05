---
title: Known limits in 0.30
nav_title: Known limits
template: chapter
chapter: 8
minutes: 10
lead: 0.30 fixed the problems that the recordings of this guide hit, also the three limits of the last version of this chapter. Four limits remain. Each one has a symptom that you can see and a way to work around it.
learn:
  - What 0.30 fixed, and the edit on a page with a named section
  - The limits that remain, with what you see and what to do
menu:
  order: 8
---

## Fixed in 0.30

The first recordings of this guide used 0.29, and the last version of
this chapter used 0.30.0-rc.2. These problems are gone:

| Before | In 0.30.0-rc.3 |
|---|---|
| An edit deleted the named sections of a page | `get_page` gives the whole body with each `---section:` marker, and the model keeps them |
| An approved dry run wrote nothing | `update_body` has no dry run. The prompt shows the diff, and an approval writes |
| The prompt showed only a call ID, and the log had no denied call | The prompt shows the diff. The log keeps each denied call with its reason |
| The agent could not change frontmatter | The `update_frontmatter` tool, with approval |
| Each edit removed the blank line after the frontmatter | The blank line stays |
| The final answer printed three times | Once, on stdout |
| A thinking model could end with an empty answer | `max_completion_tokens` in the config, and a `[note] No answer: …` line when the limit is too small |
| The model could not ask a question in the CLI | The `ask_user` tool: `[question]` on stderr, and your next line is the answer ([chapter 4](/agent-inkling-2-mini/steer-and-deny)) |
| A note of the agent was on stdout, and the exit code was 0 | Notes go to stderr after `[note]`, and the exit code tells how the session ended ([chapter 7](/agent-inkling-2-mini/scripting)) |
| A thinking model was silent while it thought | A `[thinking]` counter in a terminal, and a `[thought]` line in a log ([chapter 1](/agent-inkling-2-mini/setup)) |
| A thinking model always thought at its own level | `--reasoning-effort`, and `reasoning_effort` in the config ([chapter 1](/agent-inkling-2-mini/setup#think-less)) |

### The named section, again

<!-- Bug b498, fixed in 0.30 -->

The team page in the playground has a `contact` section. Open
[/playground/team](/playground/team) before you run this. The section has a
dashed frame on the page. In 0.29, this goal deleted the section:

```agent
#! inkling-2-mini · one sentence on a page with a section | 8.1 s | 1 prompt | +section kept
$ accent agent "Add one sentence to the first paragraph of /playground/team: we answer in English, German and Portuguese. Change nothing else." --max-steps 8 --max-seconds 300
[tool] get_page
[approval needed] call call_2eb1bbr3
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
[approval needed] reply with: approve call_2eb1bbr3  |  deny call_2eb1bbr3 <reason>
approve call_2eb1bbr3
[tool] update_body
Done. The first paragraph of `/playground/team` now ends with: "We answer in English, German and Portuguese." Nothing else was changed.
[done]
```

One line changed, and the marker is still in the context of the diff. This
time "nothing else was changed" is true, and the diff shows it.

## 1. A model can think with no counter

**You see:** a pause with no `[thinking]` line. At
`--reasoning-effort none`, `inkling-2-mini` was silent for 23 seconds
before its answer. Ollama sent no thinking at this level, but the model
still used about 2,000 tokens that were not in the answer. **Do:** use
`low` for this model. At `none`, `gemma4` really stopped thinking (see
[chapter 1](/agent-inkling-2-mini/setup#think-less)).

## 2. A script that answers prompts must also handle questions

**You see:** a wrapper that keeps stdin open and answers only the
approval prompts stops at a `[question]` line until the time limit. **Do:**
pass `--no-ask`, as `tools/approve-all.py` does, or answer the question.
A script with `</dev/null` needs nothing: the question gets the result
`no answer available`.

## 3. The model decides when to ask

**You see:** the model guesses when the goal is unclear. For the heading
goal of [chapter 4](/agent-inkling-2-mini/steer-and-deny), it chose a case
with no question. It asked only when a fact was missing. **Do:** put the
decision in the goal, or steer at the first prompt.

## 4. Exit code 0 does not check the work

**You see:** exit code 0 after a session that did not do the goal, for
example a question with no answer in safe mode. Exit code 0 also comes
with a lead that has a wrong fact. **Do:** read the answer and the diff
before you use the result. The exit code tells you only how the session
ended.

## The pattern behind the list

Every limit on this page has the same answer: the agent proposes, the diff
shows, git decides. Run each write session on a clean working tree, read
the diff at the prompt and again in git, and commit only what you read.
