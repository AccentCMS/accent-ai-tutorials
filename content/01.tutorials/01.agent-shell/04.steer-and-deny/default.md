---
title: Steer, deny, approve
nav_title: Steer, deny, approve
template: chapter
chapter: 4
minutes: 10
lead: At an approval prompt you read the diff, and you have three replies, not two. Typed text that is not a reply cancels the paused call and goes to the model. Before a write, the model can also ask you.
learn:
  - The three replies and what each one does
  - How steering changed a heading edit after one look at the diff
  - How a denial with a reason changed a rewrite
  - What the diff showed that the answer did not say
  - How to answer a question of the model
menu:
  order: 4
aliases: ["/agent-inkling-2-mini/steer-and-deny/"]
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
not say which. The model chose sentence case, without a question. The
operator wanted title case, saw the choice in the diff, and typed it at
the prompt:

```agent
#! inkling-2-mini · steering at a prompt | 24.4 s | 2 prompts | +2 headings changed
$ accent agent "Make the headings of /playground/release-notes consistent. Change nothing else." --max-steps 10 --max-seconds 300
[tool] get_page
[thought] 10 s
[approval needed] call call_z98btl3w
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
[approval needed] reply with: approve call_z98btl3w  |  deny call_z98btl3w <reason>
Use title case for every heading, like Bug Fixes. Do not change the words.
[thought] 6 s
[approval needed] call call_ls93zsi0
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
[approval needed] reply with: approve call_ls93zsi0  |  deny call_ls93zsi0 <reason>
approve call_ls93zsi0
[tool] update_body
Done. The three headings now use title case, with no words changed:

- `## New features` → `## New Features`
- `## Bug Fixes` → unchanged (already title case)
- `## known issues` → `## Known Issues`

Everything else in the page — body text, frontmatter, typos like "recieved" and "availible" — is untouched.
[done]
```

The model can ask a question ([below](#answer-a-question)), but it did
not ask here. It read the page, thought for 10 seconds, and chose. The
first call never ran. The second call used title case. "Bug Fixes"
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
#! inkling-2-mini · deny with a reason | 28.2 s | 2 prompts | +calm version written
$ accent agent "Rewrite the first paragraph of /playground/release-notes so that it is more exciting. Change nothing else." --max-steps 10 --max-seconds 300
[tool] get_page
[thought] 15 s
[approval needed] call call_mx7xr268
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
  +Get ready — Quillby 2.4 is packed with upgrades you have been asking for. Offline sync now lands on every plan, a brand-new editor toolbar puts your formatting tools front and center, and more than thirty bug fixes mean a smoother, more reliable experience. A huge thank-you to everyone whose hundreds of requests shaped this release.
   
   ## New features
   
[approval needed] reply with: approve call_mx7xr268  |  deny call_mx7xr268 <reason>
deny call_mx7xr268 Too much hype. Keep it factual and calm: at most two sentences, and keep the three things it names.
[approval needed] call call_9x37bl27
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
  +Quillby 2.4 brings offline sync to every plan, a new editor toolbar, and more than thirty bug fixes. Thank you to everyone whose requests shaped this release.
   
   ## New features
   
[approval needed] reply with: approve call_9x37bl27  |  deny call_9x37bl27 <reason>
approve call_9x37bl27
[tool] update_body
Done. The first paragraph now reads:

> Quillby 2.4 brings offline sync to every plan, a new editor toolbar, and more than thirty bug fixes. Thank you to everyone whose requests shaped this release.

It's factual and calm, stays to two sentences, and keeps the three named items. Nothing else on the page was changed. (Note: I deliberately did not fix the typos elsewhere in the body, e.g. "recieved"/"availible" — the first-paragraph rewrite was the only requested change. Happy to fix those too if you'd like.)
[done]
```

The model treated the reason as the new brief: no hype, the same three
things, and at most two sentences. It got to two sentences in a way that
the answer does not say:

- **The first sentence is gone.** "Quillby 2.4 is a big release." is not in
  the new paragraph, and "We recieved hundreds of requests for these
  features" became "Thank you to everyone whose requests shaped this
  release." The answer quotes the new paragraph, but it does not say what
  went.
- **The paragraph is one line now.** The prompt says `lines: 3 removed,
  1 added`. The page wraps its lines at about 75 characters, and the new
  paragraph is one line of 158. The page looks the same in the browser,
  but each later diff of this paragraph is one long line.
- **The answer is true, and incomplete.** "Nothing else on the page was
  changed" is correct. The diff shows what changed inside the paragraph.

To keep a sentence or the line breaks, the reason must say so, or you
deny the second try too.

The model got your reason as `denied by the user: …`, so it knew that the
reason came from you and not from the tool.

## Answer a question

When the goal lacks a fact that the model needs, the model can ask before
it writes. This goal names no price:

```agent
#! inkling-2-mini · a question before the write | 36.7 s | 1 question | 1 prompt | +price written
$ accent agent "Change the price of the Pro plan on /playground/pricing. Change nothing else." --max-steps 6 --max-seconds 300
[tool] get_page
I need to know what the new price should be — you didn't specify it.
[question] What should the new Pro plan price be?
[question] reply with one line
$7 per month
[approval needed] call call_yzmfpz4z
  update_body /playground/pricing
  file: /path/to/accent-ai-tutorials/content/03.playground/02.pricing/default.md
  lines: 1 removed, 1 added
  --- now
  +++ after the write
  @@ -9,7 +9,7 @@
   - 1 device
   - Offline sync
   
  -## Pro: $6 per month
  +## Pro: $7 per month
   
   - Unlimited notebooks
   - Up to 5 devices
[approval needed] reply with: approve call_yzmfpz4z  |  deny call_yzmfpz4z <reason>
approve call_yzmfpz4z
[tool] update_body
[tool] get_computed
[tool] get_page
Done. The Pro plan on /playground/pricing is now $7 per month. Everything else — the Free and Team plans, their feature lists, and the lead/title — is unchanged.
[done]
# 36.7 s, including about 22 s to load the model into memory
```

The model read the page, wrote one sentence about what was missing, and
asked. The question goes to stderr after `[question]`, and the second line
asks for your reply. Type one line. The model got `$7 per month` as the
result of its question, wrote the price, and read the page again to check
it.

- **A question is a step.** It counts against `--max-steps`.
- **Each line answers.** While a question is open, your next line is the
  answer, also a line that starts with `approve` or `deny`.
- **With stdin closed, nobody answers.** With `</dev/null`, the model gets
  `no answer available` and goes on. In the recording of the same goal,
  the model read the other pages, did not guess a price, and ended with an
  answer that asked for the price again. No file changed.
- **The model decides when to ask.** For the heading goal above, it did
  not ask. A question helps when a fact is missing, but you still read
  each diff.

## Denials and questions in the log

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

A question is a call of the tool `ask_user`, and your answer is its
result:

```bash
jq -c 'select(.call.name == "ask_user") | {question: .call.arguments.question, answer: .obs.lead}' .agent-session.jsonl
```

```text
{"question":"What should the new Pro plan price be?","answer":"$7 per month"}
```

## Which reply when

- **Answer** a question with one line that decides it: a value, a name,
  or a choice.
- **Approve** when the diff has the change that you asked for, and
  nothing else.
- **Steer** when the goal was not clear, or when the diff shows a choice
  that you would make differently.
- **Deny with a reason** when the change is wrong. The reason is the next
  brief, so make it an instruction: "at most two sentences", not "no".
- **Approve, then fix in git** when the change is almost right. A one-word
  correction in your editor is faster than one more turn of the model.
