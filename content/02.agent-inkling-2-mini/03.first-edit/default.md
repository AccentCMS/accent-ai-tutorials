---
title: Your first edit, and the dry-run trap
nav_title: Your first edit
template: chapter
chapter: 3
minutes: 12
lead: The first recorded edit asked for five approvals and wrote nothing. One sentence in the goal fixed it. This chapter shows both runs.
learn:
  - What happens at an approval prompt
  - Why approving a dry run writes nothing
  - The sentence that makes a local model write on the first approval
  - How to review and undo an agent edit with git
menu:
  order: 3
---

## Run 1: five approvals, no write

The release notes contain six spelling mistakes. The goal is short and
clear. The recording approved every prompt:

```agent
#! inkling-2-mini · spelling fix | 105.1 s | 5 prompts | !nothing written
$ accent agent "Fix the spelling mistakes in /playground/release-notes. Change nothing else." --max-steps 10 --max-seconds 300 --max-completion-tokens 16384
[tool] get_page
[approval needed] reply with: approve call_pchpfcy4  |  deny call_pchpfcy4 <reason>
approve call_pchpfcy4
[tool] update_body
[tool] get_page
[approval needed] reply with: approve call_d6s21r1a  |  deny call_d6s21r1a <reason>
approve call_d6s21r1a
[tool] update_body
I can see the spelling errors: "recieved", "availible", "Seperate", "occured", "teh", and "accomodate". I'll make a preview first.
[approval needed] reply with: approve call_6k8z96f3  |  deny call_6k8z96f3 <reason>
approve call_6k8z96f3
[tool] update_body
[approval needed] reply with: approve call_5wpndm6v  |  deny call_5wpndm6v <reason>
approve call_5wpndm6v
[tool] update_body
[approval needed] reply with: approve call_98gsd6gq  |  deny call_98gsd6gq <reason>
deny call_98gsd6gq no more approvals in this test
I can't complete the write — the approval step was denied ("no more approvals in this test"), so the page was not modified. The previews I generated show exactly what would change; no bytes were written.
…
[done] I can't complete the write — the approval step was denied ("no more approvals in this test"), so the page was not modified.
# git diff: empty
```

Four approvals, four `update_body` calls, and the file did not change. The
session log shows why:

```bash
jq -c 'select(.call) | {tool: .call.name, dry_run: .call.arguments.dry_run}' .agent-session.jsonl
```

```text
{"tool":"get_page","dry_run":null}
{"tool":"update_body","dry_run":true}
{"tool":"get_page","dry_run":null}
{"tool":"update_body","dry_run":true}
{"tool":"update_body","dry_run":true}
{"tool":"update_body","dry_run":true}
```

## Why an approved dry run writes nothing

`update_body` has a `dry_run` flag. Its description says that the approval
flow sends the call again with `dry_run` set to false. In 0.29 it does not.
An approval sends the call exactly as the model wrote it:

1. The model calls `update_body` with `dry_run: true`, to preview.
2. The agent stops and asks you. The prompt shows only the call ID, so you
   cannot see that this call is a preview.
3. You approve. The agent runs the preview, which writes nothing.
4. The model sees a preview result, not a write. It tries again, often
   with another preview.

`inkling-2-mini` is careful, so it previews almost every write.
`gemma4:31b-it-q8_0` writes directly, so it needed one approval for the same
kind of edit.

## Run 2: one sentence, one approval

Tell the model not to preview, and tell it how you will check its work:

```agent
#! inkling-2-mini · spelling fix, no preview | 139.4 s | 1 prompt | +6 fixes written
$ accent agent "Fix the spelling mistakes in /playground/release-notes. Change nothing else. Call update_body once with dry_run set to false. Do not preview: I review the change with git diff after you write it." --max-steps 10 --max-seconds 300 --max-completion-tokens 16384
[tool] get_page
[approval needed] reply with: approve call_m5jllhgs  |  deny call_m5jllhgs <reason>
approve call_m5jllhgs
[tool] update_body
[tool] get_computed
[tool] get_page
The fix is already applied and verified — the page body now reads with all spelling mistakes corrected:

- "recieved" → "received"
- "availible" → "available"
- "Seperate" → "Separate"
- "occured" → "occurred"
- "teh" → "the"
- "accomodate" → "accommodate"

I left everything else untouched, including the "known issues" heading's lowercase styling, which is capitalization rather than a spelling error. The update was written (dry_run=false) and the re-read confirms the corrected body. Nothing else was changed, so `git diff` will show only those word-level fixes.
[done] The fix is already applied and verified — the page body now reads with all spelling mistakes corrected:
```

One prompt, and the write is real. The model also respected "change
nothing else": it did not touch the lowercase heading, because that is not
a spelling mistake.

> [!TIP]
> Add this sentence to every edit goal for a local model: **"Call
> update_body once with dry_run set to false. Do not preview: I review the
> change with git diff after you write it."** The second part gives the
> model a reason, and the model then stops to look for a safer path.

## Review the edit

Look at the words, not the lines:

```bash
git diff --word-diff content/03.playground
```

```worddiff
Quillby 2.4 is a big release. It brings offline sync to every plan, a new
editor toolbar, and more than thirty bug fixes. We [-recieved-]{+received+} hundreds of
…
- **Offline sync.** Your notes stay [-availible-]{+available+} without a connection. Changes
…
- [-**Seperate-]{+**Separate+} notebooks for work and home.** Move a note between notebooks
…
- Fixed a crash that [-occured-]{+occurred+} when you pasted a large image.
- Search now finds notes that contain [-teh-]{+the+} search term in a table.
…
- On some Android tablets, the toolbar does not [-accomodate-]{+accommodate+} the screen width.
```

Six words changed. The plain `git diff` shows one more change: the agent
removed the blank line after the frontmatter. That line does not change the
rendered page. It is a known bug in 0.29, and it is in every agent edit
(see [chapter 8](/agent-inkling-2-mini/limits)).

## Keep it or undo it

```bash
git commit -am "Fix the spelling in the 2.4 release notes"   # keep
git restore content/03.playground                            # undo
```

If you ran `accent serve` in a second terminal, the release notes page in
the browser changed when you approved. It changes back when you restore.
