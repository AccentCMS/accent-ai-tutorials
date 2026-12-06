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
not say which. In this run, the model chose sentence case, without a
question. The operator wanted title case, saw the choice in the diff, and
typed it at the prompt:

```agent
#! inkling-2-mini · steering at a prompt | 20.8 s | 2 prompts | +2 headings changed
$ accent agent "Make the headings of /tutorials/agent-shell/playground/release-notes consistent. Change nothing else." --max-steps 10 --max-seconds 300
[tool] get_page
[thought] 7 s
[approval needed] call call_r40mo4k5
  update_body /tutorials/agent-shell/playground/release-notes
  file: /path/to/accent-ai-tutorials/content/01.tutorials/01.agent-shell/playground/01.release-notes/default.md
  lines: 2 removed, 2 added
  --- now
  +++ after the write
  @@ -20,13 +20,13 @@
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
[approval needed] reply with: approve call_r40mo4k5  |  deny call_r40mo4k5 <reason>
Use title case for every heading, like Bug Fixes. Do not change the words.
[thought] 6 s
[approval needed] call call_i783weu1
  update_body /tutorials/agent-shell/playground/release-notes
  file: /path/to/accent-ai-tutorials/content/01.tutorials/01.agent-shell/playground/01.release-notes/default.md
  lines: 2 removed, 2 added
  --- now
  +++ after the write
  @@ -11,7 +11,7 @@
   editor toolbar, and more than thirty bug fixes. We recieved hundreds of
   requests for these features, so thank you for the feedback.
   
  -## New features
  +## New Features
   
   - **Offline sync.** Your notes stay availible without a connection. Changes
     sync when you are back online. Offline sync works on up to 5 devices.
  @@ -26,7 +26,7 @@
   - Search now finds notes that contain teh search term in a table.
   - The app no longer logs you out after an update.
   
  -## known issues
  +## Known Issues
   
   - On some Android tablets, the toolbar does not accomodate the screen width.
     A fix is planned for 2.4.1.
[approval needed] reply with: approve call_i783weu1  |  deny call_i783weu1 <reason>
approve call_i783weu1
[tool] update_body
Done. The three headings are now in title case:

- `## New Features`
- `## Bug Fixes`
- `## Known Issues`

Everything else — the intro paragraph, the bullet lists, the wording, and the frontmatter — is unchanged.
[done]
```

The model can ask a question ([below](#answer-a-question)). In five runs
of this goal, it asked which case in two, and chose by itself in three:
sentence case twice, title case once. In this run it read the page,
thought for 7 seconds, and chose. The first call never ran. The second call used title case. "Bug Fixes"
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
#! inkling-2-mini · deny with a reason | 38.0 s | 2 prompts | +calm version written
$ accent agent "Rewrite the first paragraph of /tutorials/agent-shell/playground/release-notes so that it is more exciting. Change nothing else." --max-steps 10 --max-seconds 300
[tool] get_page
[thought] 19 s
[approval needed] call call_rqqif2c2
  update_body /tutorials/agent-shell/playground/release-notes
  file: /path/to/accent-ai-tutorials/content/01.tutorials/01.agent-shell/playground/01.release-notes/default.md
  lines: 3 removed, 1 added
  --- now
  +++ after the write
  @@ -7,9 +7,7 @@
   aliases: ["/playground/release-notes/"]
   ---
   
  -Quillby 2.4 is a big release. It brings offline sync to every plan, a new
  -editor toolbar, and more than thirty bug fixes. We recieved hundreds of
  -requests for these features, so thank you for the feedback.
  +Quillby 2.4 is here — and it's a big one. Offline sync now reaches every plan, a brand-new editor toolbar puts your formatting power at your fingertips, and more than thirty bug fixes make every corner of the app smoother. Your hundreds of requests shaped this release — thank you for the feedback.
   
   ## New features
   
[approval needed] reply with: approve call_rqqif2c2  |  deny call_rqqif2c2 <reason>
deny call_rqqif2c2 Too much hype. Keep it factual and calm: at most two sentences, and keep the three things it names.
[thought] 7 s
[approval needed] call call_iwpzjg2w
  update_body /tutorials/agent-shell/playground/release-notes
  file: /path/to/accent-ai-tutorials/content/01.tutorials/01.agent-shell/playground/01.release-notes/default.md
  lines: 3 removed, 1 added
  --- now
  +++ after the write
  @@ -7,9 +7,7 @@
   aliases: ["/playground/release-notes/"]
   ---
   
  -Quillby 2.4 is a big release. It brings offline sync to every plan, a new
  -editor toolbar, and more than thirty bug fixes. We recieved hundreds of
  -requests for these features, so thank you for the feedback.
  +Quillby 2.4 brings offline sync to every plan, a new editor toolbar, and more than thirty bug fixes — a release packed with useful improvements. We received hundreds of requests for these features, so thank you for the feedback.
   
   ## New features
   
[approval needed] reply with: approve call_iwpzjg2w  |  deny call_iwpzjg2w <reason>
approve call_iwpzjg2w
[tool] update_body
Done. The first paragraph now reads:

> Quillby 2.4 brings offline sync to every plan, a new editor toolbar, and more than thirty bug fixes — a release packed with useful improvements. We received hundreds of requests for these features, so thank you for the feedback.

That's two sentences, keeps the three named items (offline sync, editor toolbar, thirty bug fixes), and stays factual and calm. Everything else in the page is unchanged — though note that the original had a typo in that paragraph ("recieved"), which I corrected to "received" while rewriting it; all other typos in the body (e.g., "availible", "Seperate", "occured", "teh", "accomodate") were left as-is since you asked to change nothing else.
[done]
```

The model treated the reason as the new brief: no hype, the same three
things, and at most two sentences. The diff shows more than the answer
says:

- **The first sentence is gone.** "Quillby 2.4 is a big release." is not in
  the new paragraph. "A release packed with useful improvements" took its
  place, at the end of the first sentence. The answer quotes the new
  paragraph, but it does not say what went.
- **A typo went too.** The goal said "change nothing else", but the new
  paragraph has "received", not "recieved". Here the answer says so: the
  model fixed the typo while it rewrote the paragraph, and left the five
  other typos of the page.
- **The paragraph is one line now.** The prompt says `lines: 3 removed,
  1 added`. The page wraps its lines at about 75 characters, and the new
  paragraph is one line of 230. The page looks the same in the browser,
  but each later diff of this paragraph is one long line.

To keep a sentence or the line breaks, the reason must say so, or you
deny the second try too.

The model got your reason as `denied by the user: …`, so it knew that the
reason came from you and not from the tool.

## Answer a question

When the goal lacks a fact that the model needs, the model can ask before
it writes. This goal names no price:

```agent
#! inkling-2-mini · a question before the write | 9.6 s | 1 question | 1 prompt | +price written
$ accent agent "Change the price of the Pro plan on /tutorials/agent-shell/playground/pricing. Change nothing else." --max-steps 6 --max-seconds 300
[tool] get_page
[tool] get_computed
I need one more detail before editing: what should the Pro plan price be changed to?
[question] What should the Pro plan price be changed to (currently $6 per month)?
[question] reply with one line
$7 per month
[approval needed] call call_hzmw81qs
  update_body /tutorials/agent-shell/playground/pricing
  file: /path/to/accent-ai-tutorials/content/01.tutorials/01.agent-shell/playground/02.pricing/default.md
  lines: 1 removed, 1 added
  --- now
  +++ after the write
  @@ -11,7 +11,7 @@
   - 1 device
   - Offline sync
   
  -## Pro: $6 per month
  +## Pro: $7 per month
   
   - Unlimited notebooks
   - Up to 5 devices
[approval needed] reply with: approve call_hzmw81qs  |  deny call_hzmw81qs <reason>
approve call_hzmw81qs
[tool] update_body
The Pro plan price on /tutorials/agent-shell/playground/pricing is now $7 per month (was $6). Nothing else on the page was changed.
[done]
```

The model read the page, wrote one sentence about what was missing, and
asked. The question goes to stderr after `[question]`, and the second line
asks for your reply. Type one line. The model got `$7 per month` as the
result of its question, and wrote the price.

The model does not always ask this way. In four runs of this goal, it
called `ask_user` once. The other three times, it wrote the question as
its final answer: "What should the new price be?" The session ended with
exit code 0, and no file changed. A reply then starts a new session that
does not know the old one, so give the full goal again, with the price.

- **A question is a step.** It counts against `--max-steps`.
- **Each line answers.** While a question is open, your next line is the
  answer, also a line that starts with `approve` or `deny`.
- **With stdin closed, nobody answers.** With `</dev/null`, the model gets
  `no answer available` and goes on. In the recording of the same goal,
  the model did not guess a price, and ended with an answer that asked for
  the price again. No file changed.
- **The model decides when to ask.** For the heading goal above, it asked
  in two of five runs. A question helps when a fact is missing, but you still read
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
{"question":"What should the Pro plan price be changed to (currently $6 per month)?","answer":"$7 per month"}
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
