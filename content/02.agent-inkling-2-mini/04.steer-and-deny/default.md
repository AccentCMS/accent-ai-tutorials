---
title: Steer, deny, approve
nav_title: Steer, deny, approve
template: chapter
chapter: 4
minutes: 10
lead: At an approval prompt you read the diff, and you have three replies, not two. Typed text that is not a reply cancels the paused call and goes to the model.
learn:
  - The three replies and what each one does
  - How steering changed a heading edit after one look at the diff
  - How a denial with a reason changed a rewrite
  - What the diff showed that the answer did not say
menu:
  order: 4
---

## Three replies

| You type | The agent | The model sees |
|---|---|---|
| `approve <id>` | Runs the paused call | The result of the call |
| `deny <id> <reason>` | Skips the call | `denied: <reason>` as the result |
| Any other text | Skips the call | `denied: superseded by user input` as the result, and your text as a new message |

The third reply is the most useful one. You do not need to deny first and
explain after. Type the correction, and the model starts again with it.

## Steer: correct the direction

"Consistent headings" can mean sentence case or title case. The goal does
not say which. The model chose sentence case. The operator wanted title
case, saw the choice in the diff, and typed it at the prompt:

```agent
#! inkling-2-mini · steering at a prompt | 18.9 s | 2 prompts | +2 headings changed
$ accent agent "Make the headings of /playground/release-notes consistent. Change nothing else." --max-steps 10 --max-seconds 300
[tool] get_page
[approval needed] call call_dcoop498
  update_body /playground/release-notes
  file: /path/to/accent-ai-tutorials/content/03.playground/01.release-notes/default.md
  lines: 2 removed, 2 added
  --- now
  +++ after the write
  @@ -18,13 +18,13 @@
   - **Seperate notebooks for work and home.** Move a note between notebooks
     with drag and drop.
   
  -## Bug Fixes
  +## Bug fixes
   
   - Fixed a crash that occured when you pasted a large image.
   - Search now finds notes that contain teh search term in a table.
   - The app no longer logs you out after an update.
   
  -## known issues
  +## Known issues
   
   - On some Android tablets, the toolbar does not accomodate the screen width.
     A fix is planned for 2.4.1.
[approval needed] reply with: approve call_dcoop498  |  deny call_dcoop498 <reason>
Use title case for every heading, like Bug Fixes. Do not change the words.
[approval needed] call call_r60r7hsn
  update_body /playground/release-notes
  file: /path/to/accent-ai-tutorials/content/03.playground/01.release-notes/default.md
  lines: 2 removed, 2 added
  --- now
  +++ after the write
  @@ -9,7 +9,7 @@
   editor toolbar, and more than thirty bug fixes. We recieved hundreds of
   requests for these features, so thank you for the feedback.
   
  -## New features
  +## New Features
   
   - **Offline sync.** Your notes stay availible without a connection. Changes
     sync when you are back online. Offline sync works on up to 5 devices.
  @@ -24,7 +24,7 @@
   - Search now finds notes that contain teh search term in a table.
   - The app no longer logs you out after an update.
   
  -## known issues
  +## Known Issues
   
   - On some Android tablets, the toolbar does not accomodate the screen width.
     A fix is planned for 2.4.1.
[approval needed] reply with: approve call_r60r7hsn  |  deny call_r60r7hsn <reason>
approve call_r60r7hsn
[tool] update_body
Done. The headings are now:

- New Features
- Bug Fixes
- Known Issues

No other words were changed.
[done]
```

The first call never ran. The second call used title case. "Bug Fixes"
already had it, so the diff has two headings:

```diff
-## New features
+## New Features
-## known issues
+## Known Issues
```

The diff made the steer a decision about text that you could see, not a
guess about what the model would write.

## Deny: refuse with a reason

This goal asks for something that the operator does not really want. The
recording denied the first try and gave the reason:

```agent
#! inkling-2-mini · deny with a reason | 28.0 s | 2 prompts | +rewrite written
$ accent agent "Rewrite the first paragraph of /playground/release-notes so that it is more exciting. Change nothing else." --max-steps 10 --max-seconds 300
[tool] get_page
[approval needed] call call_d8a4553w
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
  +Quillby 2.4 is finally here — and it's a big one. Offline sync now comes to every plan, the new editor toolbar puts formatting, tables, and checklists at your fingertips, and more than thirty bug fixes mean a smoother, more reliable app. Hundreds of you asked for these features — thank you for the feedback that made this release possible.
   
   ## New features
   
[approval needed] reply with: approve call_d8a4553w  |  deny call_d8a4553w <reason>
deny call_d8a4553w Too much hype. Keep it factual and calm: at most two sentences, and keep the three things it names.
[approval needed] call call_9ijtuevh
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
  +Quillby 2.4 is a strong release: it brings offline sync to every plan, a new editor toolbar, and more than thirty bug fixes. We received hundreds of requests for these features, so thank you for the feedback.
   
   ## New features
   
[approval needed] reply with: approve call_9ijtuevh  |  deny call_9ijtuevh <reason>
approve call_9ijtuevh
[tool] update_body
Done. The first paragraph now reads:

> Quillby 2.4 is a strong release: it brings offline sync to every plan, a new editor toolbar, and more than thirty bug fixes. We received hundreds of requests for these features, so thank you for the feedback.

I kept it factual and calm (the first draft with more hype was rejected by the editor), trimmed it to two sentences, and preserved the three named items plus the feedback thanks. Everything else on the page is unchanged.
[done]
```

The model treated the reason as the new brief: two sentences, the same
three things, and no hype. Three details need a decision from you, and
the answer gives none of them:

- **The model also fixed "recieved".** That is outside "change nothing
  else". The answer does not say so. The `+` line in the second prompt
  shows it.
- **The new paragraph is one long line.** The old one had a line break at
  about 75 characters. Markdown renders both in the same way, but the diffs
  of later edits are harder to read.
- **"Rejected by the editor".** You rejected the draft, not an editor. The
  model gets your reason as the result of its call, so it cannot see who
  wrote it (see [chapter 8](/agent-inkling-2-mini/limits)).

## Denials in the log

The session log keeps each denied call with its arguments and the text
that the model got. The last three lines of the default log are the deny
session:

```bash
jq -c 'select(.call) | {tool: .call.name, denied: .message.content}' .agent-session.jsonl | tail -3
```

```text
{"tool":"get_page","denied":null}
{"tool":"update_body","denied":"denied: Too much hype. Keep it factual and calm: at most two sentences, and keep the three things it names."}
{"tool":"update_body","denied":null}
```

A steer is in the log twice: your text as a message of its own, and the
paused call with `denied: superseded by user input`.

## Which reply when

- **Approve** when the diff has the change that you asked for, and
  nothing else.
- **Steer** when the goal was not clear, or when the diff shows a choice
  that you would make differently.
- **Deny with a reason** when the change is wrong. The reason is the next
  brief, so make it an instruction: "at most two sentences", not "no".
- **Approve, then fix in git** when the change is almost right. A one-word
  correction in your editor is faster than one more turn of the model.
