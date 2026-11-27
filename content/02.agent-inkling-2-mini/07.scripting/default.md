---
title: "Script it: pipes, safe mode, branches"
nav_title: Script it
template: chapter
chapter: 7
minutes: 12
lead: accent agent is a normal command. It reads stdin, writes stdout and stderr, and exits. Three patterns turn it into a tool for the boring parts.
learn:
  - Which stream carries which line
  - A pipe from the agent into update-frontmatter, in 6 seconds
  - Safe mode with </dev/null, where every write is denied
  - Agent work on a git branch, reviewed as one diff
menu:
  order: 7
---

## Two streams

| Stream | Carries |
|---|---|
| stdout | The model's text, including the final answer |
| stderr | `[tool]`, `[approval needed]`, `[resume]` and `[done] <answer>` |
| stdin | Your replies: `approve`, `deny`, or steering text |

The `[done]` line on stderr is the easiest line to parse. It holds the
first line of the final answer. For a one-line answer, that is the whole
answer.

## Pattern 1: the agent writes text, a tool writes the file

The agent has no frontmatter tool. `accent content update-frontmatter` has
one. Connect them:

```bash
LEAD=$(accent agent "Suggest a better lead for /playground/release-notes: one sentence of at most 20 words that names the three main changes. Answer with the sentence only. Do not edit anything." \
  --max-steps 4 --max-completion-tokens 16384 \
  2>&1 >/dev/null </dev/null | sed -n 's/^\[done\] //p')

accent content update-frontmatter /playground/release-notes --set "lead=$LEAD" --format plain
```

The recorded run took 6.1 seconds for both commands:

```text
changes: {"action":"set","field":"lead","new_value":"Quillby 2.4 adds offline sync, a new editor toolbar, and separate work and home notebooks, plus fixes.","old_value":"What changed in Quillby 2.4."}
file_path: /path/to/accent-ai-tutorials/./content/03.playground/01.release-notes/default.md
unchanged: false
url: /playground/release-notes
written: true
```

```diff
 author: Release team
-lead: What changed in Quillby 2.4.
+lead: Quillby 2.4 adds offline sync, a new editor toolbar, and separate work and home notebooks, plus fixes.
 ---
```

`file_path` is the absolute path of the page file on your machine. One
field changed, and nothing else. Two details make the pipe work:

- `2>&1 >/dev/null` sends stderr into the pipe and drops stdout. The order
  of the two redirections is important.
- `</dev/null` closes stdin. The session cannot write, which is correct for
  a session that only suggests text. The next pattern shows this.

The two runs gave two different sentences for the same goal (compare
[chapter 6](/agent-inkling-2-mini/goals)). Add `--dry-run` to `update-frontmatter` when
you want to read the sentence before it is written.

## Pattern 2: safe mode

When stdin is closed, the agent cannot receive an approval. It denies each
write as soon as the model asks for it. This recording asked for an edit
on purpose:

```agent
#! inkling-2-mini · stdin from /dev/null | 3 writes denied | +0 bytes written
$ accent agent "Fix the spelling mistakes in /playground/release-notes. Call update_body with dry_run set to false. Do not preview." --max-steps 6 --max-completion-tokens 16384 </dev/null
[tool] get_page
[approval needed] reply with: approve call_l54rckm2  |  deny call_l54rckm2 <reason>
[tool] get_page
[tool] get_computed
[approval needed] reply with: approve call_qz3e5ani  |  deny call_qz3e5ani <reason>
[approval needed] reply with: approve call_z550xkhm  |  deny call_z550xkhm <reason>
[tool] get_computed
I attempted the write, but it could not be completed: the approval flow for the update was denied ("user channel closed"), so no changes were saved to /playground/release-notes. I won't keep retrying a closed channel, but here is the corrected text with the spelling mistakes fixed — you can apply it manually:
…
[done] I attempted the write, but it could not be completed: the approval flow for the update was denied ("user channel closed"), so no changes were saved to /playground/release-notes.
# git status: no change
```

Each prompt got the denial `user channel closed`, and no file changed. The
model then printed the corrected body, so even a safe-mode session gives a
useful result.

> [!TIP]
> Use `</dev/null` for every session that must not write: audits, reports,
> suggestions, and sessions in CI.

## Pattern 3: an agent branch

For a batch of edits, let the agent work on a branch and review the whole
branch as one diff. The helper `tools/approve-all.py` in this site starts
`accent agent` and approves each prompt. Use it **only** on a branch:

```bash
git switch -c agent/faq-facts
python3 tools/approve-all.py "Make /playground/faq agree with /playground/pricing. Change only the facts that disagree. Call update_body with dry_run set to false. Do not preview." \
  --max-steps 8 --max-completion-tokens 16384
git diff main
```

```agent
#! inkling-2-mini · approve-all on a branch | 297 s | 1 write | +3 facts fixed
$ python3 tools/approve-all.py "Make /playground/faq agree with /playground/pricing. Change only the facts that disagree. Call update_body with dry_run set to false. Do not preview." --max-steps 8 --max-completion-tokens 16384
[tool] get_page
[tool] get_page
[approval needed] reply with: approve call_y3o1yrte  |  deny call_y3o1yrte <reason>
approve call_y3o1yrte
[tool] update_body
[tool] get_page
[tool] get_page
[tool] get_page
[tool] get_page
[tool] get_page
**What was done**
…
- Changes applied to the FAQ body (only the facts that disagreed with pricing):
  - Free plan notebooks: 5 → **3** (pricing: 3)
  - Pro monthly price: $8 → **$6** (pricing: $6/month)
  - Pro offline-sync devices: 3 → **5** (pricing: up to 5)
…
- One flag, not changed: the FAQ still says Pro costs "$80 per year," but the pricing page makes no mention of an annual price. Since that's not a disagreement (it's simply unstated there), I left it alone per "change only the facts that disagree." If you want the annual figure removed or confirmed, that's a one-line edit you may want to make.
…
[done] **What was done**
```

```diff
-The Free plan includes 5 notebooks. Upgrade to Pro for unlimited notebooks.
+The Free plan includes 3 notebooks. Upgrade to Pro for unlimited notebooks.
-Pro costs $8 per month, or $80 per year.
+Pro costs $6 per month, or $80 per year.
-Offline sync works on up to 3 devices on the Pro plan.
+Offline sync works on up to 5 devices on the Pro plan.
```

The three facts are correct. Three details are for the reviewer:

- **The answer points at a new problem, but does not see it.** The model
  flagged "$80 per year" only because the pricing page has no yearly
  price. The real problem is worse: 12 × $6 is $72, so the yearly plan now
  costs more than the monthly one. A human must catch that.
- **The session was slow.** The model read the FAQ four more times to
  check its write, until the step budget stopped it. That is why the answer
  has the "What was done" form of a budget summary (see
  [chapter 5](/agent-inkling-2-mini/budgets)).
- **The branch is real.** This repository has it: `git log agent/faq-facts`.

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
  python3 tools/approve-all.py "Fix the spelling mistakes in $url. Change nothing else. Call update_body once with dry_run set to false. Do not preview." \
    --max-steps 6 --max-completion-tokens 16384 --session-log "logs/spelling${url//\//-}.jsonl"
done
git diff main --stat
```

One page for each session keeps each goal small and each log separate.
