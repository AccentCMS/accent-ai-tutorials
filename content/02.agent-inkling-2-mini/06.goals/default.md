---
title: Write goals that work
nav_title: Write goals that work
template: chapter
chapter: 6
minutes: 10
lead: The goal is the only instruction that the model receives from you. Four parts make a goal that a small local model follows on the first try. A frontmatter edit needs one more.
learn:
  - The four parts of a good goal
  - Every goal in this guide, and what it gave
  - A one-answer goal that finished in 7 seconds
  - Why a frontmatter edit must name the field
menu:
  order: 6
---

## Four parts

| Part | Example | Why |
|---|---|---|
| **Target** | `/playground/release-notes` | The model reads one page instead of the site. |
| **Change** | "Fix the spelling mistakes" | One kind of change for each session. |
| **Limit** | "Change nothing else." / "Do not edit anything." | The model reports what it left alone, and why. |
| **Answer** | "Answer with the sentence only." / "Quote the sentence from each page." | An answer that you can check or use in a script. |

## Every goal in this guide

| Goal (shortened) | Time | Prompts | Result |
|---|---|---|---|
| List every page, with the word count… (`--max-completion-tokens 4096`) | 65.8 s | 0 | **No answer**: the model thought until the limit |
| The same, with the limit of 16384 from the config | 40.3 s | 0 | Full table; the word counts are estimates, which the model marked with ~ |
| Compare three pages, quote each disagreement | 20.2 s | 0 | All 3 contradictions, quoted exactly |
| Fix the spelling. Change nothing else. | 16.2 s | 1 | 6 correct fixes |
| Make the headings consistent | 18.9 s | 2 | Title case, after one steering message |
| Rewrite the first paragraph to be more exciting | 28.0 s | 2 | Calm version, after one denial with a reason; one word fixed that the goal did not name |
| Fix every page under /playground (`--max-steps 3`) | 32.4 s | 0 | No writes; a correct plan |
| Compare three pages, resumed after a kill | 41.7 s | 0 | Full answer with no new reads, and two more findings |
| Suggest a better lead, sentence only | 7.0 s | 0 | One sentence, ready to use |
| Write a better lead | 23.0 s | 1 | **Wrong place**: the first paragraph of the body, not the `lead` field |
| Set the frontmatter field lead to a better lead | 9.3 s | 1 | The `lead` field, one sentence |
| Make the FAQ agree with the pricing page | 27.6 s | 1 | 3 correct facts; "$80 per year" left as it was |
| Add one sentence to /playground/team | 11.8 s | 1 | Sentence added, named section kept |

The two worst results came from goals that looked clear: an inventory at
the default completion limit, and a lead with no field name. The best
results came from goals that named the page, the change and the form of
the answer.

## Ask for an answer that you can use

The fastest session in this guide asks for one sentence and nothing else:

```agent
#! inkling-2-mini · one answer | 7.0 s | 1 read | +ready to use
$ accent agent "Suggest a better lead for /playground/release-notes: one sentence of at most 20 words that names the three main changes. Answer with the sentence only. Do not edit anything." --max-steps 4 --max-seconds 200
[tool] get_page
Quillby 2.4 adds offline sync on all plans, a new editor toolbar, and separate work and home notebooks.
[done]
```

The sentence can get into the page in two ways. The agent can write it
with `update_frontmatter`, after your approval (next section). Or a script
writes it with `accent content update-frontmatter`
([chapter 7](/agent-inkling-2-mini/scripting) connects the two with a pipe).

## Name the field

"Lead" has two meanings: the frontmatter field `lead`, and the first
paragraph of the body. The model sees only five frontmatter fields, and
`lead` is not one of them (see [chapter 8](/agent-inkling-2-mini/limits)). So
this goal went to the body:

```agent
#! inkling-2-mini · a lead with no field name | 28.2 s | 2 prompts | +lead field written, after a denial
$ accent agent "Write a better lead for /playground/release-notes: one sentence of at most 20 words that names the three main changes. Change nothing else." --max-steps 6 --max-seconds 300
[tool] get_page
[approval needed] call call_h7zgdve4
  update_body /playground/release-notes
  file: /path/to/accent-ai-tutorials/content/03.playground/01.release-notes/default.md
  lines: 3 removed, 1 added
  --- now
  +++ after the write
  @@ -5,9 +5,7 @@
   lead: What changed in Quillby 2.4.
   ---
   
  -Quillby 2.4 is a big release. It brings offline sync to every plan, a new
  -editor toolbar, and more than thirty bug fixes. We recieved hundreds of
  -requests for these features, so thank you for the feedback.
  +Quillby 2.4 brings offline sync on every plan, a new editor toolbar, and separate work and home notebooks.
   
   ## New features
   
[approval needed] reply with: approve call_h7zgdve4  |  deny call_h7zgdve4 <reason>
deny call_h7zgdve4 Not the body. The lead is the field lead in the frontmatter of the page. Set it with update_frontmatter.
[approval needed] call call_4kee2ctu
  update_frontmatter /playground/release-notes
  file: /path/to/accent-ai-tutorials/content/03.playground/01.release-notes/default.md
  set lead: What changed in Quillby 2.4. -> Quillby 2.4 brings offline sync on every plan, a new editor toolbar, and separate work and home notebooks.
  lines: 1 removed, 1 added
  --- now
  +++ after the write
  @@ -2,7 +2,7 @@
   title: Quillby 2.4 release notes
   date: 2026-11-02
   author: Release team
  -lead: What changed in Quillby 2.4.
  +lead: Quillby 2.4 brings offline sync on every plan, a new editor toolbar, and separate work and home notebooks.
   ---
   
   Quillby 2.4 is a big release. It brings offline sync to every plan, a new
[approval needed] reply with: approve call_4kee2ctu  |  deny call_4kee2ctu <reason>
approve call_4kee2ctu
[tool] update_frontmatter
Done. The lead is now: "Quillby 2.4 brings offline sync on every plan, a new editor toolbar, and separate work and home notebooks." (19 words, names the three main changes). Nothing else was changed.
[done]
```

The first prompt names `update_body`, and its diff replaces three lines
of the body with one. That is the wrong tool and the wrong place. The
denial named the field and the tool, and the next call was right. A
prompt for `update_frontmatter` has one more line: `set`, with the field,
the old value and the new value.

In an earlier run of the same goal, the recording approved the first
prompt without reading it. The first paragraph of the release notes was
gone, and the answer said "Nothing else in the page was changed". Read the
prompt.

Name the field in the goal, and the first call is right:

```agent
#! inkling-2-mini · the field named in the goal | 9.3 s | 1 prompt | +lead field written
$ accent agent "Set the frontmatter field lead of /playground/release-notes to a better lead: one sentence of at most 20 words that names the three main changes. Change nothing else." --max-steps 6 --max-seconds 300
[tool] get_page
[approval needed] call call_q3b2tdv4
  update_frontmatter /playground/release-notes
  file: /path/to/accent-ai-tutorials/content/03.playground/01.release-notes/default.md
  set lead: What changed in Quillby 2.4. -> Quillby 2.4 adds offline sync, a new editor toolbar, and separate notebooks for work and home.
  lines: 1 removed, 1 added
  --- now
  +++ after the write
  @@ -2,7 +2,7 @@
   title: Quillby 2.4 release notes
   date: 2026-11-02
   author: Release team
  -lead: What changed in Quillby 2.4.
  +lead: Quillby 2.4 adds offline sync, a new editor toolbar, and separate notebooks for work and home.
   ---
   
   Quillby 2.4 is a big release. It brings offline sync to every plan, a new
[approval needed] reply with: approve call_q3b2tdv4  |  deny call_q3b2tdv4 <reason>
approve call_q3b2tdv4
[tool] update_frontmatter
Done. The lead is now:

> Quillby 2.4 adds offline sync, a new editor toolbar, and separate notebooks for work and home.

That's one sentence, 16 words, naming the three main changes (offline sync, editor toolbar, separate work/home notebooks). Nothing else was changed.
[done]
```

## Checklist

- [ ] One page, or a short list of named pages.
- [ ] One kind of change.
- [ ] "Change nothing else", or "Do not edit anything".
- [ ] The form of the answer.
- [ ] For a frontmatter change, the name of the field.
- [ ] Only numbers that a tool can supply. On this site, no tool returns a
      word count, so the model estimated the counts.
