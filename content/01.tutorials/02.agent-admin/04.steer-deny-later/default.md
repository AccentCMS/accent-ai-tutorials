---
title: Steer, deny, later
nav_title: Steer, deny, later
template: chapter
chapter: 4
minutes: 9
lead: You stay in the loop while the agent works. Deny a write with a reason, add to the goal while the run goes on, put a write off with Later, and answer a question of the model.
learn:
  - How to deny a write with a reason, and what to check in the next diff
  - How to steer a running session
  - What Later and the attention dot do
  - How to answer a question, and why a reply after the end starts again
aliases: ["/agent-admin-chat/steer-deny-later/"]
---

## Deny with a reason

The FAQ page disagrees with the pricing page. This goal names the page
that is correct:

```text
Make /tutorials/agent-admin/playground/faq agree with /tutorials/agent-admin/playground/pricing. The pricing page is correct.
```

The agent read both pages, and the model thought for 4 s. At 6.1 s, the
first dialog showed three changes:

```diff
-The Free plan includes 5 notebooks. Upgrade to Pro for unlimited notebooks.
+The Free plan includes 3 notebooks. Upgrade to Pro for unlimited notebooks.
…
-Pro costs $8 per month, or $80 per year.
+Pro costs $6 per month.
…
-Offline sync works on up to 3 devices on the Pro plan.
+Offline sync works on up to 5 devices on the Pro plan.
```

The model removed the yearly price. The pricing page has none. Say that
you know the yearly price. Type the reason in the field, then
click **Deny**:

<figure class="shot shot--dialog">

![The approval dialog with the reason Keep the yearly price. Pro costs $60 per year. in the Denial reason field.](deny-reason.png)

<figcaption>The reason goes to the model with the denial.</figcaption>
</figure>

The panel showed *Write denied.* The model thought for 6 s, and at
14.5 s the second dialog came:

```diff
-Pro costs $8 per month, or $80 per year.
+Pro costs $6 per month, or $60 per year.
```

The other two changes stayed the same. After **Approve**, the agent read
the page again to check it. The session ended at 22.8 s, and the answer
said:

```text
Done. I updated `/tutorials/agent-admin/playground/faq` to agree with `/tutorials/agent-admin/playground/pricing`:

- Free plan notebooks: 5 → **3**
- Pro price: $8/month, $80/year → **$6/month, $60/year** (per your note to keep the yearly price)
- Pro devices for offline sync: 3 → **5**

…

One thing worth flagging: the pricing page itself doesn't mention a yearly Pro price at all — the $60/year figure now comes only from the FAQ. I kept it since you explicitly asked to keep the yearly price, but you may want to add it to the pricing page as well if you want both to state it.
```

The panel shows *Write denied.* without your reason. The session log
keeps it ([chapter 5](/tutorials/agent-admin/records/)).

### Compare the second diff with the first

In an earlier take of the same goal, the reason asked for a change that
the first diff already had: *Do not give a yearly price. The pricing
page has none, so remove it.* The model thought for 22 s and wrote:

```text
Understood — removing the yearly price. Re-sending the edit with that change:
```

The second diff was the same as the first, line by line. The reply
spoke of a change that did not happen. Read the new diff before you
approve it, and do not rely on the text of the model.

## Steer a running session

While the run goes on, the box at the bottom stays open. A message that
you send during a run goes to the model as a steer. It does not start a
new goal. This goal fixes the headings:

```text
Use sentence case for every heading on /tutorials/agent-admin/playground/release-notes.
```

At 2.4 s, after the agent read the page, a second message went in:

```text
Also link the words "every plan" in the first paragraph to /tutorials/agent-admin/playground/pricing.
```

The panel showed it as your message at 2.6 s. The model took both into
account, but as two writes. The first dialog came at 12.0 s, with the
headings only:

```diff
-## Bug Fixes
+## Bug fixes
…
-## known issues
+## Known issues
```

## Later, and the attention dot

Click **Later** when you need time, for example to look at another page
first. The dialog closes. Nothing is written, and the run waits.

In the recording, the panel was closed and the **Pages** screen was
opened. The **Agent chat** button in the top bar showed a dot:

<figure class="shot shot--native">

![The right end of the admin top bar. The Agent chat button has an orange dot.](attention-dot.png)

<figcaption>The dot shows on every admin screen while the agent waits for you.</figcaption>
</figure>

The dot also shows when the model asks a question. Open the panel. The
header has **Review pending write**:

<figure class="shot shot--panel">

![The chat panel after the move to the Pages screen. The transcript is empty. The header shows a Review pending write button, and the status line says A write is waiting for your approval.](review-pending.png)

<figcaption>After the move to another screen, the transcript is empty. The pending write is still there.</figcaption>
</figure>

**Review pending write** opened the same dialog again. After **Approve**,
the agent read the page, ran `list_pages` to check that `/tutorials/agent-admin/playground/pricing`
exists, and asked for the second write at 25.1 s:

```diff
-Quillby 2.4 is a big release. It brings offline sync to every plan, a new
+Quillby 2.4 is a big release. It brings offline sync to [every plan](/tutorials/agent-admin/playground/pricing), a new
```

After the second **Approve**, the session ended at 29.3 s.

> [!NOTE]
> A move to another admin screen loads the panel again. It gets back the
> state of the run: a pending write, a question, or the final answer. It
> does not get back the lines of the transcript.

## Answer a question

When the goal lacks a fact, the model can ask. This goal names no price:

```text
Change the price of the Pro plan on /tutorials/agent-admin/playground/pricing. Change nothing else.
```

The agent read the page. At 4.8 s, the question came:

<figure class="shot shot--panel">

![The chat panel with a question of the model in a box with a blue border: What should the Pro plan's price be changed to? The status line says Waiting for your answer — reply below.](question.png)

<figcaption>A question has a blue border. Type the answer in the same box.</figcaption>
</figure>

The answer `$7 per month` went in at 5.4 s. At 8.3 s, the dialog showed
one changed line:

```diff
-## Pro: $6 per month
+## Pro: $7 per month
```

After **Approve**, the agent ran `get_page` and `get_computed` to check
the page. The session ended at 16.0 s.

## A reply after the end starts again

A model does not always use a question. This goal asks for one:

```text
Add a sentence about our support hours to the contact section of
/tutorials/agent-admin/playground/team. Ask me for the hours before you write anything.
```

The model read the page and gave its question as the **final answer**,
with a green border, after 3.7 s:

```text
Before I write anything, what are our support hours?
```

The session ended. The reply `Monday to Friday, 9:00 to 17:00 Zurich
time.` then started a **new run**. The panel still showed the old
messages, but the new run did not know them. It ran `list_pages`, read
seven pages, and then asked:

```text
The message "Monday to Friday, 9:00 to 17:00 Zurich time." is ambiguous — where should these hours go? For example: update the "Meet the team" page contact section to state support hours, add a support-hours line to the FAQ, or something else?
```

After the answer `Put them in the contact section of /tutorials/agent-admin/playground/team.`,
the write was correct:

```diff
 **Contact support**. We answer within one working day.
+
+Support hours: Monday to Friday, 9:00 to 17:00 Zurich time.
```

> [!TIP]
> Look at the status line before you type. *Waiting for your answer*
> means that your text goes to the model as an answer. *Session ended*
> means that your text is a new goal. Then write the full goal, with the
> page and the fact.
