---
title: Write goals that work
nav_title: Write goals that work
template: chapter
chapter: 6
minutes: 8
lead: The goal is the only instruction that the model receives from you. Five parts make a goal that a small local model follows on the first try.
learn:
  - The five parts of a good goal
  - Every goal in this guide, and what it gave
  - A one-answer goal that finished in 5.7 seconds
menu:
  order: 6
---

## Five parts

| Part | Example | Why |
|---|---|---|
| **Target** | `/playground/release-notes` | The model reads one page instead of the site. |
| **Change** | "Fix the spelling mistakes" | One kind of change for each session. |
| **Limit** | "Change nothing else." | The model reports what it left alone, and why. |
| **Write mode** | "Call update_body once with dry_run set to false. Do not preview: I review the change with git diff after you write it." | One approval instead of several (see [chapter 3](/agent-inkling-2-mini/first-edit)). |
| **Answer** | "Answer with the sentence only." / "Quote the sentence from each page." | An answer that you can check or use in a script. |

A goal for a read-only session replaces the write mode with "Do not edit
anything."

## Every goal in this guide

| Goal (shortened) | Time | Prompts | Result |
|---|---|---|---|
| List every page, with the word count… | 86.9 s | 0 | **Empty answer** at the default completion limit |
| The same, with `--max-completion-tokens 16384` | 103.6 s | 0 | Full table; the word counts are estimates, which the model marked with ~ |
| Compare three pages, quote each disagreement | 40.5 s | 0 | All 3 contradictions, quoted exactly |
| Fix the spelling. Change nothing else. | 105.1 s | 5 | **Nothing written**: four approved dry runs |
| The same, plus the write-mode sentence | 139.4 s | 1 | 6 correct fixes |
| Make the headings consistent | 44.6 s | 2 | Sentence case, after one steering message |
| Rewrite the first paragraph to be more exciting | 76.6 s | 2 | Calm version, after one denial with a reason |
| Fix every page under /playground (`--max-steps 3`) | 49.1 s | 0 | No writes; a correct plan |
| Add one sentence to /playground/team | 36.0 s | 2 | Sentence added, **named section deleted** (see [chapter 8](/agent-inkling-2-mini/limits)) |
| Suggest a better lead, sentence only | 5.7 s | 0 | One sentence, ready to use |
| Make the FAQ agree with the pricing page | 297 s | 1 | 3 correct facts; 5 extra reads to verify |

The two worst results came from goals that looked clear: an inventory with
a number that no tool supplies, and an edit with no write mode. The best
results came from goals that named the page, the change and the form of
the answer.

## Ask for an answer that you can use

The fastest session in this guide asks for one sentence and nothing else:

```agent
#! inkling-2-mini · one answer | 5.7 s | 1 read | +ready to use
$ accent agent "Suggest a better lead for /playground/release-notes: one sentence of at most 20 words that names the three main changes. Answer with the sentence only. Do not edit anything." --max-steps 4 --max-seconds 200 --max-completion-tokens 16384
[tool] get_page
Quillby 2.4 brings offline sync to every plan, a new editor toolbar, and separate notebooks for work and home.
[done] Quillby 2.4 brings offline sync to every plan, a new editor toolbar, and separate notebooks for work and home.
```

The agent cannot write frontmatter, and `lead` is a frontmatter field. That
does not matter: the model writes the sentence, and `accent content
update-frontmatter` writes the file. [Chapter 7](/agent-inkling-2-mini/scripting)
connects the two with a pipe.

## Checklist

- [ ] One page, or a short list of named pages.
- [ ] One kind of change.
- [ ] "Change nothing else", or "Do not edit anything".
- [ ] The write-mode sentence, for an edit with a local model.
- [ ] The form of the answer.
- [ ] Only numbers that a tool can supply. On this site, no tool returns a
      word count, so the model estimated the counts.
- [ ] No page with a `---section:` marker (see [chapter 8](/agent-inkling-2-mini/limits)).
