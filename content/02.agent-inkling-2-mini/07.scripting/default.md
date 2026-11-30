---
title: "Script it: pipes, safe mode, branches"
nav_title: Script it
template: chapter
chapter: 7
minutes: 12
lead: accent agent is a normal command. It reads stdin, writes stdout and stderr, and exits. Three patterns turn it into a tool for the boring parts.
learn:
  - Which stream carries which line
  - A pipe from the agent into update-frontmatter, in 4 seconds
  - Safe mode with </dev/null, where every write is denied
  - Agent work on a git branch, reviewed as one diff
menu:
  order: 7
---

## Two streams

| Stream | Carries |
|---|---|
| stdout | The model's text, including the final answer, and the agent's notes in square brackets, such as `[No answer: …]` |
| stderr | Log lines, `[tool]`, `[approval needed]` with the diff, `[resume]` and `[done]` |
| stdin | Your replies: `approve`, `deny`, or steering text |

To use the answer in a script, read stdout and drop stderr. Two details
decide whether the result is usable:

- **stdout has all the text of the session.** When the model writes text
  before a tool call, that text is on stdout too. A goal for a script
  must ask for the answer only.
- **A note is not an error.** When the model stops at the completion limit
  with no text, stdout has the `[No answer: …]` note, and the exit code is
  0. Check the text before you use it.

## Pattern 1: the agent writes text, a tool writes the file

The agent suggests the sentence. `accent content update-frontmatter`
writes it:

```bash
LEAD=$(accent agent "Suggest a better lead for /playground/release-notes: one sentence of at most 20 words that names the three main changes. Answer with the sentence only. Do not edit anything." \
  --max-steps 4 2>/dev/null </dev/null)

case "$LEAD" in
  ""|"["*) echo "no lead: $LEAD" >&2 ;;
  *) accent content update-frontmatter /playground/release-notes --set "lead=$LEAD" --format plain ;;
esac
```

The recorded run took 4.1 seconds for both commands:

```text
changes: {"action":"set","field":"lead","new_value":"Quillby 2.4 adds offline sync on every plan, a new editor toolbar, and separate notebooks for work and home.","old_value":"What changed in Quillby 2.4."}
file_path: /path/to/accent-ai-tutorials/content/03.playground/01.release-notes/default.md
unchanged: false
url: /playground/release-notes
written: true
```

```diff
 author: Release team
-lead: What changed in Quillby 2.4.
+lead: Quillby 2.4 adds offline sync on every plan, a new editor toolbar, and separate notebooks for work and home.
 ---
```

`file_path` is the absolute path of the page file on your machine. One
field changed, and nothing else. Three details make the pipe work:

- `2>/dev/null` drops stderr, so only the answer gets into `LEAD`.
- `</dev/null` closes stdin. The session cannot write, which is correct for
  a session that only suggests text. The next pattern shows this.
- The `case` stops an empty answer or a note in square brackets before it
  reaches the file.

The runs in this guide gave a different sentence each time for the same
goal (compare [chapter 6](/agent-inkling-2-mini/goals)). Add `--dry-run` to
`update-frontmatter` when you want to read the sentence before it is
written. The agent can also write the field itself with
`update_frontmatter`, after your approval. Chapter 6 shows how.

## Pattern 2: safe mode

When stdin is closed, the agent cannot receive an approval. It denies each
write as soon as the model asks for it. This recording asked for an edit
on purpose:

```agent
#! inkling-2-mini · stdin from /dev/null | 13.9 s | 1 write denied | +0 bytes written
$ accent agent "Fix the spelling mistakes in /playground/release-notes. Change nothing else." --max-steps 6 </dev/null
[tool] get_page
[approval needed] call call_08pevtwm
  update_body /playground/release-notes
  file: /path/to/accent-ai-tutorials/content/03.playground/01.release-notes/default.md
  lines: 6 removed, 6 added
  --- now
  +++ after the write
  @@ -6,25 +6,25 @@
   ---
   
   Quillby 2.4 is a big release. It brings offline sync to every plan, a new
  -editor toolbar, and more than thirty bug fixes. We recieved hundreds of
  +editor toolbar, and more than thirty bug fixes. We received hundreds of
   requests for these features, so thank you for the feedback.
  …
[approval needed] reply with: approve call_08pevtwm  |  deny call_08pevtwm <reason>
I found the spelling mistakes in `/playground/release-notes`, but the edit did not go through — the write was denied ("user channel closed"), so the page is unchanged. Here's what's wrong in the current body, so you can apply it once the channel is back:

- "recieved" → "received"
- "availible" → "available"
- "Seperate" → "Separate"
- "occured" → "occurred"
- "teh" → "the"
- "accomodate" → "accommodate"
…
[done]
# git status: no change
```

The prompt got the denial `user channel closed`, and no file changed. The
agent still printed the diff on stderr, and the model listed each fix, so
even a safe-mode session gives a useful result.

> [!TIP]
> Use `</dev/null` for every session that must not write: audits, reports,
> suggestions, and sessions in CI.

## Pattern 3: an agent branch

For a batch of edits, let the agent work on a branch and review the whole
branch as one diff. The helper `tools/approve-all.py` in this site starts
`accent agent` and approves each prompt. Use it **only** on a branch:

```bash
git switch -c agent/faq-facts
python3 tools/approve-all.py "Make /playground/faq agree with /playground/pricing. Change only the facts that disagree." \
  --max-steps 8
git diff main
```

```agent
#! inkling-2-mini · approve-all on a branch | 27.6 s | 1 write | +3 facts fixed
$ python3 tools/approve-all.py "Make /playground/faq agree with /playground/pricing. Change only the facts that disagree." --max-steps 8
[tool] get_page
[tool] get_page
[approval needed] call call_jke755pg
  update_body /playground/faq
  file: /path/to/accent-ai-tutorials/content/03.playground/03.faq/default.md
  lines: 3 removed, 3 added
  --- now
  +++ after the write
  @@ -5,15 +5,15 @@
   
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
   
[approval needed] reply with: approve call_jke755pg  |  deny call_jke755pg <reason>
approve call_jke755pg
[tool] update_body
Done. I changed only the three facts in `/playground/faq` that contradicted `/playground/pricing`:

- Free plan notebooks: 5 → **3** (pricing lists Free with 3 notebooks)
- Pro price: $8/month → **$6/month** (pricing lists Pro at $6/month)
- Offline sync devices: 3 → **5** (pricing lists Pro with up to 5 devices)

Left as-is: the "$80 per year" figure (pricing doesn't state an annual price, so it's not contradicted), the version-history durations (Pro 30 days / Team 1 year — already matches), and the "share on Team plan" answer (matches "Shared notebooks" on Team).
[done]
```

The three facts are correct, and `git diff main` has the same three lines
as the prompt. Two details are for the reviewer:

- **The answer points at a new problem, but does not see it.** The model
  left "$80 per year" because the pricing page has no yearly price. The
  real problem is worse: 12 × $6 is $72, so the yearly plan now costs more
  than the monthly one. A human must catch that. The resumed audit in
  [chapter 5](/agent-inkling-2-mini/budgets) saw that $80 did not match $8 a
  month, but no run saw the new problem.
- **The branch is real.** This repository has it:
  `git diff origin/main origin/agent/faq-facts` shows the three lines.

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
for url in /playground/release-notes /playground/faq /playground/pricing; do
  python3 tools/approve-all.py "Fix the spelling mistakes in $url. Change nothing else." \
    --max-steps 6 --session-log "logs/spelling${url//\//-}.jsonl"
done
git diff main --stat
```

One page for each session keeps each goal small and each log separate.
