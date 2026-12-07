---
title: Known limits in 0.30
nav_title: Known limits
template: chapter
chapter: 8
minutes: 5
lead: The recordings of this guide hit four limits of accent agent. Each one has a symptom that you can see and a way to work around it.
learn:
  - The four limits, with what you see and what to do
  - The one habit that covers all of them
menu:
  order: 8
aliases: ["/agent-inkling-2-mini/limits/"]
---

## 1. A model can think with no counter

**You see:** a pause with no `[thinking]` line. At
`--reasoning-effort none`, `inkling-2-mini` was silent for 25 seconds
before its answer. Ollama sent no thinking at this level, but the model
still used about 2,500 tokens that were not in the answer. **Do:** use
`low` for this model. At `none`, `gemma4` really stopped thinking (see
[chapter 1](/tutorials/agent-shell/setup#think-less)).

## 2. A script that answers prompts must also handle questions

**You see:** a wrapper that keeps stdin open and answers only the
approval prompts stops at a `[question]` line until the time limit. **Do:**
pass `--no-ask`, as `tools/approve-all.py` does, or answer the question.
A script with `</dev/null` needs nothing: the question gets the result
`no answer available`.

## 3. The model decides when to ask

**You see:** the model guesses when the goal is unclear, and asks in
different ways. For the heading goal of
[chapter 4](/tutorials/agent-shell/steer-and-deny), it chose a case with no
question in three of five runs. For the price goal, where a fact was
missing, it asked with `ask_user` in one of four runs. The other three
times, it wrote the question as its final answer, and the session ended.
**Do:** put the decision and the facts in the goal, or steer at the first
prompt. After a question in the final answer, start again with the full
goal.

## 4. Exit code 0 does not check the work

**You see:** exit code 0 after a session that did not do the goal, for
example a question with no answer in safe mode, or a question as the
final answer. **Do:** read the answer and the diff
before you use the result. The exit code tells you only how the session
ended.

## The pattern behind the list

Every limit on this page has the same answer: the agent proposes, the diff
shows, git decides. Run each write session on a clean working tree, read
the diff at the prompt and again in git, and commit only what you read.
