---
title: "Script it: pipes, safe mode, branches"
nav_title: Script it
template: chapter
chapter: 7
minutes: 12
lead: accent agent is a normal command. It reads stdin, writes stdout and stderr, and exits. Three patterns turn it into a tool for the boring parts.
learn:
  - Which stream carries which line
  - The exit codes, and a pipe from the agent into update-frontmatter
  - Safe mode with </dev/null, where every write is denied
  - Agent work on a git branch, reviewed as one diff
menu:
  order: 7
aliases: ["/agent-inkling-2-mini/scripting/"]
---

## Three streams and an exit code

| Stream | Carries |
|---|---|
| stdout | The text of the model, and nothing else: the final answer, and the text that the model writes before a tool call or a question |
| stderr | Log lines, `[tool]`, `[thinking]` or `[thought]`, `[question]`, `[approval needed]` with the diff, `[note]`, `[resume]` and `[done]` |
| stdin | Your replies: `approve`, `deny`, steering text, or the answer to a question |

The exit code tells how the session ended:

| Exit code | The session ended because | stdout has |
|---|---|---|
| 0 | The model answered | The answer |
| 1 | An error stopped the session, for example a model that Ollama does not have | Nothing |
| 3 | A limit stopped the model before it wrote text ([chapter 1](/tutorials/agent-shell/setup)) | Nothing |
| 4 | A limit stopped the answer | The text so far |
| 5 | A budget ran out ([chapter 5](/tutorials/agent-shell/budgets)) | The summary of what the model did |

To use the answer in a script, read stdout, drop stderr, and check the
exit code. Two details decide whether the result is usable:

- **stdout has all the text of the model.** When the model writes text
  before a tool call or a question, that text is on stdout too. A goal for
  a script must ask for the answer only.
- **Exit code 0 means that the model answered, not that it did the work.**
  The price goal of [chapter 4](/tutorials/agent-shell/steer-and-deny), run
  with stdin closed, asked for the price, got no answer, and ended with
  exit code 0 and an answer that asked for the price again.

## Pattern 1: the agent writes text, a tool writes the file

The agent suggests the sentence. `accent content update-frontmatter`
writes it, but only when the agent exits with 0:

```bash
if LEAD=$(accent agent "Suggest a better lead for /tutorials/agent-shell/playground/release-notes: one sentence of at most 20 words that names the three main changes. Answer with the sentence only. Do not edit anything." \
    --max-steps 4 2>/dev/null </dev/null); then
  accent content update-frontmatter /tutorials/agent-shell/playground/release-notes --set "lead=$LEAD" --format plain
else
  echo "no lead (exit code $?)" >&2
fi
```

The recorded run took 6.6 seconds for both commands:

```text
changes: {"action":"set","field":"lead","new_value":"Quillby 2.4 adds offline sync to every plan, a new editor toolbar, and separate work and home notebooks.","old_value":"What changed in Quillby 2.4."}
file_path: /path/to/accent-ai-tutorials/content/01.tutorials/01.agent-shell/playground/01.release-notes/default.md
unchanged: false
url: /tutorials/agent-shell/playground/release-notes
written: true
```

```diff
 author: Release team
-lead: What changed in Quillby 2.4.
+lead: Quillby 2.4 adds offline sync to every plan, a new editor toolbar, and separate work and home notebooks.
 noindex: true
```

`file_path` is the absolute path of the page file on your machine. One
field changed, and nothing else. The same script, with
`--max-completion-tokens 64` added to force a turn with no answer, stopped
after 0.7 seconds and changed no file:

```text
no lead (exit code 3)
```

Three details make the pipe work:

- `2>/dev/null` drops stderr, so only the answer gets into `LEAD`.
- `</dev/null` closes stdin. The session cannot write, which is correct for
  a session that only suggests text (the next pattern shows this). A
  question of the model gets the result `no answer available`.
- The `if` writes the lead only after exit code 0. An empty answer, a cut
  answer or a summary never reaches the file.

The runs in this guide gave a different sentence each time for the same
goal (compare [chapter 6](/tutorials/agent-shell/goals)). Check the facts of
each one before it goes into a page. Add `--dry-run` to
`update-frontmatter` when you want to read the sentence before it is
written. The agent can also write the field itself with
`update_frontmatter`, after your approval. Chapter 6 shows how.

## Pattern 2: safe mode

When stdin is closed, the agent cannot receive an approval. It denies each
write as soon as the model asks for it. This recording asked for an edit
on purpose:

```agent
#! inkling-2-mini · stdin from /dev/null | 15.0 s | 1 write denied | +0 bytes written
$ accent agent "Fix the spelling mistakes in /tutorials/agent-shell/playground/release-notes. Change nothing else." --max-steps 6 </dev/null
[tool] get_page
[thought] 7 s
[approval needed] call call_yi5zwmxw
  update_body /tutorials/agent-shell/playground/release-notes
  file: /path/to/accent-ai-tutorials/content/01.tutorials/01.agent-shell/playground/01.release-notes/default.md
  lines: 6 removed, 6 added
  --- now
  +++ after the write
  @@ -8,25 +8,25 @@
   ---
   
   Quillby 2.4 is a big release. It brings offline sync to every plan, a new
  -editor toolbar, and more than thirty bug fixes. We recieved hundreds of
  +editor toolbar, and more than thirty bug fixes. We received hundreds of
   requests for these features, so thank you for the feedback.
…
[approval needed] reply with: approve call_yi5zwmxw  |  deny call_yi5zwmxw <reason>
I read the page and prepared the corrected body, but the write was not applied — the update was denied ("user channel closed"). Nothing was changed on the page.

The spelling mistakes I found, for reference, are:
- "recieved" → "received"
- "availible" → "available"
- "Seperate" → "Separate"
- "occured" → "occurred"
- "teh" → "the"
- "accomodate" → "accommodate"

I did not touch anything else, and I did not make any changes. If you can re-open the approval channel (or retry the write), I can apply the same fix immediately.
[done]
```

The prompt got the denial `user channel closed`, and no file changed. The
agent still printed the diff on stderr, and the model listed each fix, so
even a safe-mode session gives a useful result. A question in safe mode
gets the result `no answer available`, and the session goes on.

> [!TIP]
> Use `</dev/null` for every session that must not write: audits, reports,
> suggestions, and sessions in CI.

## Pattern 3: an agent branch

For a batch of edits, let the agent work on a branch and review the whole
branch as one diff. The helper `tools/approve-all.py` in this site starts
`accent agent` and approves each prompt. Use it **only** on a branch:

```bash
git switch -c agent/faq-facts
python3 tools/approve-all.py "Make /tutorials/agent-shell/playground/faq agree with /tutorials/agent-shell/playground/pricing. Change only the facts that disagree." \
  --max-steps 8
git diff main
```

```agent
#! inkling-2-mini · approve-all on a branch | 56.1 s | 1 write | +3 facts fixed
$ python3 tools/approve-all.py "Make /tutorials/agent-shell/playground/faq agree with /tutorials/agent-shell/playground/pricing. Change only the facts that disagree." --max-steps 8
[tool] get_page
[tool] get_page
[thought] 9 s
[tool] get_computed
[tool] get_computed
[thought] 26 s
[approval needed] call call_rft9b6xo
  update_body /tutorials/agent-shell/playground/faq
  file: /path/to/accent-ai-tutorials/content/01.tutorials/01.agent-shell/playground/03.faq/default.md
  lines: 3 removed, 3 added
  --- now
  +++ after the write
  @@ -7,15 +7,15 @@
   
   ## How many notebooks does the Free plan include?
   
  -The Free plan includes 5 notebooks. Upgrade to Pro for unlimited notebooks.
  +The Free plan includes 3 notebooks. Upgrade to Pro for unlimited notebooks.
   
   ## How much does Pro cost?
   
  -Pro costs $8 per month, or $80 per year.
  +Pro costs $6 per month, or $80 per year.
   
   ## On how many devices does offline sync work?
   
  -Offline sync works on up to 3 devices on the Pro plan.
  +Offline sync works on up to 5 devices on the Pro plan.
   
   ## How long does Quillby keep the version history?
   
[approval needed] reply with: approve call_rft9b6xo  |  deny call_rft9b6xo <reason>
approve call_rft9b6xo
[tool] update_body
[thought] 9 s
Done. The FAQ now agrees with the pricing page on the facts that disagreed:

- Free plan: 5 notebooks → **3 notebooks**
- Pro price: $8 per month → **$6 per month**
- Offline sync on Pro: up to 3 devices → **up to 5 devices**

Left as-is: the FAQ's "$80 per year" figure (the pricing page states no yearly price, so nothing in it contradicts that), and the version-history (Pro 30 days / Team 1 year) and Team-plan sharing facts, which already match. Note the pricing page gives no annual figure, so the yearly rate was not changed.
[done]
```

The model thought for 9 and 26 seconds before the write. The three facts
are correct, and `git diff main` has the same three lines as the prompt.
Three details are for the reviewer:

- **The answer points at a new problem, but does not see it.** The model
  left "$80 per year" because the pricing page has no yearly price. The
  real problem is worse: 12 × $6 is $72, so the yearly plan now costs more
  than the monthly one. The resumed audit in
  [chapter 5](/tutorials/agent-shell/budgets) noted that no other page
  confirms "$80 per year", but no session in this guide did the sum. A
  reviewer must catch it.
- **The script turns off questions.** `approve-all.py` cannot answer a
  question, so it adds `--no-ask` to the command. Without the flag, a
  question waits until the time limit of the session, 900 seconds by
  default, and the session ends with a summary and exit code 5. With the
  flag, the price goal of chapter 4 read the other pages, did not guess a
  price, and ended with a summary that asked for it, after 25 seconds and
  with exit code 5: the model used up its 6 steps.
- **The branch is real.** This repository has it:
  `git diff origin/main...origin/agent/faq-facts` shows the three lines.
  The three dots compare the branch with the commit that it started from.
  You can also see the diff
  [on GitHub](https://github.com/AccentCMS/accent-ai-tutorials/compare/main...agent/faq-facts),
  without a clone.

Merge the branch when the diff is right. Delete it when it is not:

```bash
git switch main
git merge agent/faq-facts        # keep
git branch -D agent/faq-facts    # discard
```

### More than one page

The same pattern, one session for each page, on one branch (a pattern,
not a recorded run):

```bash
git switch -c agent/spelling
for url in /tutorials/agent-shell/playground/release-notes /tutorials/agent-shell/playground/faq /tutorials/agent-shell/playground/pricing; do
  python3 tools/approve-all.py "Fix the spelling mistakes in $url. Change nothing else." \
    --max-steps 6 --session-log "logs/spelling${url//\//-}.jsonl"
done
git diff main --stat
```

One page for each session keeps each goal small and each log separate.
