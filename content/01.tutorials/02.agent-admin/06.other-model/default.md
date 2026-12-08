---
title: "Try another model: qwen4"
nav_title: Try another model
template: chapter
chapter: 6
minutes: 7
lead: The sessions of chapters 2 to 4 ran again in the admin chat with qwen4:35b-a3b. Most ended in less than 15 seconds, and the model asked each time that a fact was missing. It also removed a line in the first write to each page, and one write put a link in the wrong place.
learn:
  - How to switch the model of the admin chat
  - How qwen4 and inkling-2-mini compared, session by session
  - The line that qwen4 removed, and where the dialog shows it
  - What qwen4 did with a denial that did not fit its diff
  - A wrong write that the recorder approved, and how the model fixed it
---

## Switch the model

The chat panel runs the model of the agent block in `config.yaml`. Set
the model, and start `accent serve` again:

```yaml
agent:
  enabled: true
  llm:
    provider: openai
    endpoint: http://127.0.0.1:11434
    model: qwen4:35b-a3b
    max_completion_tokens: 16384
```

The model needs Ollama 0.40.21 or later.
[Chapter 9 of tutorial 1](/tutorials/agent-shell/other-model/) shows what
`ollama show` says about it, and compares it with `inkling-2-mini` in the
shell.

## How these sessions ran

The scripts of this tutorial ran the session files of chapters 2 to 4
again: the same goals, the same reasons and the same clicks. The session
with the support hours ran three times. The second denial of chapter 4
ran once more, with an answer ready for a question.

- **Setup.** `accent` 0.30.0-rc.3 with `accent serve --no-tls`, Ollama
  0.40.21, the same license and the same Mac as the other chapters, on
  2026-12-08. The model was in memory before the first session.
- **The clicks.** A script clicked the buttons, as the session file said.
  It did not read the diffs. That matters in
  [one session](#a-wrong-write-approved-then-fixed).

## The same sessions, both models

| Chapter | Session | `inkling-2-mini` | `qwen4:35b-a3b` |
|---|---|---|---|
| 2 | Compare the FAQ with the pricing page, read only | 22.1 s: 3 facts | 9.6 s: 3 facts |
| 3 | Spelling fix | 15.3 s: 6 lines changed | 7.6 s: 6 lines changed, **1 removed** |
| 4 | Deny: keep the yearly price | 34.2 s: the yearly price in the second diff | 12.1 s: the yearly price in the second diff |
| 4 | Deny with a reason that the first diff already met | 160.2 s: the same diff again, and a sentence in the answer that is not true | **a question about the reason**; in a second take, 14.7 s and a true answer |
| 4 | Steer, Later, Review pending write | 31.3 s: 3 dialogs | 22.2 s: 4 dialogs, **a wrong link** and its fix |
| 4 | Change the price, with no price in the goal | 18.4 s: asked | 5.7 s: asked |
| 4 | Add the support hours, ask first | 5 takes: asked in 3, a question as the final answer in 2 | 3 takes: asked in each, 5.9 to 7.1 s |

Each session of `qwen4` that ended was faster than the same session of
`inkling-2-mini`, and it found the same three facts.
When a fact was missing, it asked with a question each time, in the
panel. So no reply of the operator started a new run, as in
[chapter 4](/tutorials/agent-admin/steer-deny-later/#a-reply-after-the-end-starts-again).

## A line that no goal asked for

The dialog of the spelling fix, with `qwen4`:

<figure class="shot shot--dialog">

![The Agent write approval dialog for the spelling fix. It says lines: 7 removed, 6 added. Under the three dashes of the frontmatter, a line holds only a minus sign.](blank-line-dialog.png)

<figcaption>Six fixed words, but 7 removed lines. The line with only a minus sign is the blank line after the frontmatter.</figcaption>
</figure>

The six words are right. The seventh removed line is the blank line
after the frontmatter. `qwen4` removed it in the first write to each
page, in every session: 12 of its 14 dialogs showed it. The other two
came after a first write to the same page. The final answer of the
spelling fix said:

```text
Everything else — including the "known issues" heading capitalization, formatting, and frontmatter — is unchanged.
```

The built page does not change. `git diff` and the **Diff** view of the
page editor do. In tutorial 1, a denial did not bring the line back
([chapter 9](/tutorials/agent-shell/other-model/#a-denial-did-not-bring-it-back)).
In the dialog, look for a line with only a minus sign under the `---` of
the frontmatter, and compare the `lines:` count with the change that you
expect.

## A denial that did not fit the diff

[Chapter 4](/tutorials/agent-admin/steer-deny-later/#compare-the-second-diff-with-the-first)
denied the first diff with the reason *Do not give a yearly price. The
pricing page has none, so remove it.* The first diff had already removed
the yearly price. `inkling-2-mini` sent the same diff again, and its
answer said that the first attempt had kept the yearly price.

`qwen4` also removed the yearly price in its first diff. After the same
denial, it thought for 3 seconds, and asked:

<figure class="shot shot--panel">

![The chat panel. After Write denied, the model writes: My proposed edit already removed the yearly price — but the operator's note suggests something didn't line up, so let me check before resubmitting. Then a question with a blue border asks whether to resubmit the same corrected FAQ body, or whether the yearly price should be removed from somewhere else as well. The status line says Waiting for your answer — reply below.](denial-question.png)

<figcaption>The model read the reason against its own diff, and asked.</figcaption>
</figure>

The session file had no answer for a question, so the run waited until
the recorder stopped after 300 seconds. A question waits for you like a
dialog: the dot on the **Agent chat** button shows it on every admin
screen.

In a second take, with the answer *You are right: your edit removed it.
Send the same edit again.* ready, `qwen4` did not ask. Its second diff
changed only the order of the two parts of one sentence, and its answer
was true:

```text
- **Pro price:** $8/month → $6/month (no yearly price mentioned, matching the pricing page)
```

The same model, the same goal and the same reason: once a question, once
a new diff. Compare each new diff with the one before it, with any
model.

## A wrong write, approved, then fixed

The steer of [chapter 4](/tutorials/agent-admin/steer-deny-later/#steer-a-running-session)
asks for a link on the words "every plan". With `qwen4`, the first
dialog had the headings only, as with `inkling-2-mini`. After **Later** and **Review pending write**, the
script approved the headings. At 14.0 s, the third dialog came:

<figure class="shot shot--dialog">

![The Agent write approval dialog. The new line says: Quillby 2.4 is a big release. It brings [every plan](/tutorials/agent-admin/playground/pricing), followed by the old words.](wrong-link-dialog.png)

<figcaption>The link goes in front of the words, and the words stay: "It brings every plan offline sync to every plan".</figcaption>
</figure>

```diff
-Quillby 2.4 is a big release. It brings offline sync to every plan, a new
+Quillby 2.4 is a big release. It brings [every plan](/tutorials/agent-admin/playground/pricing) offline sync to every plan, a new
```

A reader denies this diff. The script approved it, as its session file
said. Right after the write, with no new read, the model wrote "I need to
correct that edit — I placed the link in the wrong spot", and at 19.2 s
the fourth dialog came:

```diff
-Quillby 2.4 is a big release. It brings [every plan](/tutorials/agent-admin/playground/pricing) offline sync to every plan, a new
+Quillby 2.4 is a big release. It brings offline sync to [every plan](/tutorials/agent-admin/playground/pricing), a new
```

After **Approve**, the session ended at 21.6 s. The final answer named
the mistake:

```text
Note: my first attempt put the link in the wrong place; the corrected version above is what's live on the page now.
```

For five seconds, the page had the wrong sentence. With a model that
corrects itself, the dialog is still the place to stop a wrong write: do
not approve a diff that you have not read
([chapter 3](/tutorials/agent-admin/approve/)).

## Which model for the admin chat?

In these sessions, each run of `qwen4` that ended took 5.7 to 22.2
seconds. The model asked each time that a fact was missing, and once it
read a denial against its own diff. It also removed a line that no goal asked
for, and it wrote one wrong link. Its answers named the link, but not
the line. Read every dialog, with every model.
