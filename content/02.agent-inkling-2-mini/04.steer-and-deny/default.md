---
title: Steer, deny, approve
nav_title: Steer, deny, approve
template: chapter
chapter: 4
minutes: 10
lead: At an approval prompt you have three replies, not two. Typed text that is not a reply cancels the paused call and goes to the model.
learn:
  - The three replies and what each one does
  - How steering changed a heading edit before it was written
  - How a denial with a reason changed a rewrite
  - What the CLI does not show you, and what to use instead
menu:
  order: 4
---

## Three replies

| You type | The agent | The model sees |
|---|---|---|
| `approve <id>` | Runs the paused call | The result of the call |
| `deny <id> <reason>` | Skips the call | `denied: <reason>` as the result |
| Any other text | Skips the call | `denied: superseded by user input` as the result, then your text as a new message |

The third reply is the most useful one. You do not need to deny first and
explain after. Type the correction, and the model starts again with it.

## Steer: correct the direction

"Consistent headings" can mean title case or sentence case. The goal does
not say which. The recording typed the answer at the first prompt, instead
of an approval:

```agent
#! inkling-2-mini · steering at a prompt | 44.6 s | 2 prompts | +2 headings fixed
$ accent agent "Make the headings of /playground/release-notes consistent. Change nothing else. Call update_body with dry_run set to false. Do not preview." --max-steps 10 --max-seconds 300 --max-completion-tokens 16384
[tool] get_page
[approval needed] reply with: approve call_kgxetnlj  |  deny call_kgxetnlj <reason>
Use sentence case for every heading, like New features. Do not change the words.
[approval needed] reply with: approve call_purmbvaq  |  deny call_purmbvaq <reason>
approve call_purmbvaq
[tool] update_body
[tool] get_page
The headings are now consistent in sentence case — this was already applied (the write went through and the page now reads):

- `## New features` (unchanged)
- `## Bug fixes` (was `## Bug Fixes`)
- `## Known issues` (was `## known issues`)

Nothing else in the body was altered — the paragraph text, the bullet lists, and the frontmatter are exactly as they were. No further changes were needed, so I didn't make another write.
[done] The headings are now consistent in sentence case — this was already applied (the write went through and the page now reads):
```

The first call never ran. The second call used sentence case, and the
diff has exactly the two headings:

```diff
-## Bug Fixes
+## Bug fixes
-## known issues
+## Known issues
```

## Deny: refuse with a reason

This goal asks for something that the operator does not really want. The
recording denied the first try and gave the reason:

```agent
#! inkling-2-mini · deny with a reason | 76.6 s | 2 prompts | +rewrite written
$ accent agent "Rewrite the first paragraph of /playground/release-notes so that it is more exciting. Change nothing else. Call update_body with dry_run set to false. Do not preview." --max-steps 10 --max-seconds 300 --max-completion-tokens 16384
[tool] get_page
[approval needed] reply with: approve call_9dm0hj8m  |  deny call_9dm0hj8m <reason>
deny call_9dm0hj8m Too much hype. Keep it factual and calm: at most two sentences, and keep the three things it names.
[approval needed] reply with: approve call_var714ad  |  deny call_var714ad <reason>
approve call_var714ad
[tool] update_body
[tool] get_page
The rewrite is done and already in place — the operator's feedback superseded the "more exciting" direction, so the first paragraph was rewritten to be factual and calm instead. The current first paragraph reads:

> Quillby 2.4 brings offline sync to every plan, a new editor toolbar, and more than thirty bug fixes. We received hundreds of requests for these features, so thank you for the feedback.

It's two sentences and keeps the three things the original named (offline sync on every plan, the new editor toolbar, and 30+ bug fixes).
…
[done] The rewrite is done and already in place — the operator's feedback superseded the "more exciting" direction, so the first paragraph was rewritten to be factual and calm instead. The current first paragraph reads:
```

The model treated the reason as the new brief. The result:

```diff
-Quillby 2.4 is a big release. It brings offline sync to every plan, a new
-editor toolbar, and more than thirty bug fixes. We recieved hundreds of
-requests for these features, so thank you for the feedback.
+Quillby 2.4 brings offline sync to every plan, a new editor toolbar, and more than thirty bug fixes. We received hundreds of requests for these features, so thank you for the feedback.
```

Two details in this diff need a decision from you:

- The model also fixed "recieved". That is outside "change nothing else".
  It said so in its answer, which is why you must read the answer.
- The new paragraph is one long line. The old one had a line break at
  about 75 characters. Markdown renders both in the same way, but the diffs
  of later edits will be harder to read.

## What the CLI does not show

The approval prompt shows the call ID and nothing else. You do not see the
tool arguments, the new body, or whether the call is a dry run. A denied
call is also not in the session log: the log keeps only the denial.

So in the CLI, a decision at the prompt is a decision about the direction,
not about the text. Use the information that you have:

- **The goal.** You know what you asked for. Steer when the goal was
  unclear, as in the heading example.
- **The model's text.** The model often says what it will do before the
  call, for example "I'll make a preview first".
- **Git, after the write.** Approve, read `git diff`, and keep or restore.

> [!NOTE]
> The admin chat panel of `accent serve` shows the full call in its
> approval dialog, with the arguments. It needs a license and
> `agent.enabled: true`. Use it when you must read the text before it is
> written.
