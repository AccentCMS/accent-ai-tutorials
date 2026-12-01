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
| `deny <id> <reason>` | Skips the call | `denied by the user: <reason>` as the result |
| Any other text | Skips the call, and each later call of the same turn | `denied: superseded by user input` as the result, then your text as a new message |

The third reply is the most useful one. You do not need to deny first and
explain after. Type the correction, and the model plans again from it.

## Steer: correct the direction

"Consistent headings" can mean sentence case or title case. The goal does
not say which. The model chose sentence case. The operator wanted title
case, saw the choice in the diff, and typed it at the prompt:

```agent
#! inkling-2-mini · steering at a prompt | 28.6 s | 2 prompts | +2 headings changed
$ accent agent "Make the headings of /playground/release-notes consistent. Change nothing else." --max-steps 10 --max-seconds 300
[tool] get_page
[tool] list_pages
[tool] get_page
[tool] get_page
[approval needed] call call_ahhsvdoa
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
[approval needed] reply with: approve call_ahhsvdoa  |  deny call_ahhsvdoa <reason>
Use title case for every heading, like Bug Fixes. Do not change the words.
[approval needed] call call_8xfoxyx5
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
[approval needed] reply with: approve call_8xfoxyx5  |  deny call_8xfoxyx5 <reason>
approve call_8xfoxyx5
[tool] update_body
Done. The three headings on /playground/release-notes are now in title case:

- "New Features" (was "New features")
- "Bug Fixes" (was already "Bug Fixes" — unchanged)
- "Known Issues" (was "known issues")

No other words, punctuation, or content were changed.
[done]
```

Before the first prompt, the model also read the FAQ and the pricing
page, to see how the other pages write their headings. The first call
never ran. The second call used title case. "Bug Fixes" already had it,
so the diff has two headings:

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
#! inkling-2-mini · deny with a reason | 24.4 s | 2 prompts | +calm version written
$ accent agent "Rewrite the first paragraph of /playground/release-notes so that it is more exciting. Change nothing else." --max-steps 10 --max-seconds 300
[tool] get_page
[approval needed] call call_oowzwfqz
  update_body /playground/release-notes
  file: /path/to/accent-ai-tutorials/content/03.playground/01.release-notes/default.md
  lines: 3 removed, 5 added
  --- now
  +++ after the write
  @@ -5,9 +5,11 @@
   lead: What changed in Quillby 2.4.
   ---
   
  -Quillby 2.4 is a big release. It brings offline sync to every plan, a new
  -editor toolbar, and more than thirty bug fixes. We recieved hundreds of
  -requests for these features, so thank you for the feedback.
  +Quillby 2.4 is here — and it's a big one. Offline sync now reaches every
  +plan, a brand-new editor toolbar puts every tool at your fingertips, and
  +more than thirty bug fixes mean a faster, smoother experience. All of this
  +comes from the hundreds of requests you sent us — thank you for the
  +feedback.
   
   ## New features
   
[approval needed] reply with: approve call_oowzwfqz  |  deny call_oowzwfqz <reason>
deny call_oowzwfqz Too much hype. Keep it factual and calm: at most two sentences, and keep the three things it names.
[approval needed] call call_050ewcgw
  update_body /playground/release-notes
  file: /path/to/accent-ai-tutorials/content/03.playground/01.release-notes/default.md
  lines: 2 removed, 1 added
  --- now
  +++ after the write
  @@ -6,8 +6,7 @@
   ---
   
   Quillby 2.4 is a big release. It brings offline sync to every plan, a new
  -editor toolbar, and more than thirty bug fixes. We recieved hundreds of
  -requests for these features, so thank you for the feedback.
  +editor toolbar, and more than thirty bug fixes.
   
   ## New features
   
[approval needed] reply with: approve call_050ewcgw  |  deny call_050ewcgw <reason>
approve call_050ewcgw
[tool] update_body
Done. The first paragraph now reads:

> Quillby 2.4 is a big release. It brings offline sync to every plan, a new editor toolbar, and more than thirty bug fixes.

Two sentences, keeping the three named items, no hype. Everything else in the page is unchanged.
[done]
```

The model treated the reason as the new brief: no hype, the same three
things, and at most two sentences. It got to two sentences in a way that
the answer does not say:

- **The thanks are gone.** The second prompt has two `-` lines and one `+`
  line. The model kept the first two sentences as they were and deleted
  the third, with the thanks for the feedback.
- **The answer is true, and incomplete.** "Two sentences" and "Everything
  else in the page is unchanged" are both correct. Nothing in the answer
  says that a sentence went. The diff shows it.
- **The reason allowed it.** "At most two sentences" is what the model
  did. To keep the thanks, the reason must say so, or you deny the second
  try too.

The model got your reason as `denied by the user: …`, so it knew that the
reason came from you and not from the tool.

## Denials in the log

The session log keeps each denied call with its arguments and the text
that the model got. The last three lines of the default log are the deny
session:

```bash
jq -c 'select(.call) | {tool: .call.name, denied: .message.content}' .agent-session.jsonl | tail -3
```

```text
{"tool":"get_page","denied":null}
{"tool":"update_body","denied":"denied by the user: Too much hype. Keep it factual and calm: at most two sentences, and keep the three things it names."}
{"tool":"update_body","denied":null}
```

A steer is in the log twice: first the paused call with
`denied: superseded by user input`, then your text as a message of its
own. The model gets them in the same order.

## Which reply when

- **Approve** when the diff has the change that you asked for, and
  nothing else.
- **Steer** when the goal was not clear, or when the diff shows a choice
  that you would make differently.
- **Deny with a reason** when the change is wrong. The reason is the next
  brief, so make it an instruction: "at most two sentences", not "no".
- **Approve, then fix in git** when the change is almost right. A one-word
  correction in your editor is faster than one more turn of the model.
