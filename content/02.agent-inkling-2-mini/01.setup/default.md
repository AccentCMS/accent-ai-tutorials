---
title: Connect a local model
nav_title: Connect a local model
template: chapter
chapter: 1
minutes: 10
lead: Four lines of config connect accent agent to Ollama. A fifth decides whether a thinking model gives you an answer or a note that it ran out of room.
learn:
  - The agent block for Ollama, and the details that matter
  - Why a thinking model needs a larger completion limit
  - What the stream shows, and what it does not show
  - Why git comes before the first session
  - How inkling-2-mini and gemma4 compare on the same goals
menu:
  order: 1
---

## Check the model

`accent agent` works with every model that can call tools. Ask Ollama what
the model can do:

```bash
ollama show inkling-2-mini
```

```text
  Capabilities
    completion
    vision
    tools
    thinking
        levels     false, true, none, minimal,
                     low, medium, high, xhigh, max
        default    high
```

The list must include `tools`. `thinking` is important too: it is the
reason for the last line of the config in the next section.

## Add the agent block

Put the provider settings in `config.yaml`, so that each session needs
only a goal. This site already has the block:

{% tabs %}
{% tab label="config.yaml" %}

```yaml
agent:
  enabled: false        # the admin chat panel; the CLI ignores it
  llm:
    provider: openai    # Ollama speaks the OpenAI-compatible API
    endpoint: http://127.0.0.1:11434
    model: inkling-2-mini
    max_completion_tokens: 16384
```

{% /tab %}
{% tab label="Flags only" %}

```bash
accent agent "List every page. Do not edit anything." \
  --provider openai \
  --endpoint http://127.0.0.1:11434 \
  --model inkling-2-mini \
  --max-completion-tokens 16384
```

A flag always overrides the config value. Use `--model` to try another
model without a change to the file.

{% /tab %}
{% /tabs %}

Four details cause most setup failures:

| Setting | Use | Not |
|---|---|---|
| `provider` | `openai` | `ollama`. The agent has two providers: `openai` and `anthropic`. |
| `endpoint` | `http://127.0.0.1:11434` | `…/v1`. The agent adds `/v1/chat/completions` itself. |
| API key | none | A local endpoint needs no key. For a remote one, set `ACCENTCMS_AGENT_API_KEY`. The agent never reads `OPENAI_API_KEY`. |
| `max_completion_tokens` | `16384` for a thinking model | The default, 4096. The next section shows why. |

## The first session, and no answer

The first session asks for a simple inventory. To see what happens without
the last line of the config, give the default limit as a flag:

```agent
#! inkling-2-mini · default completion limit | 65.8 s | !no answer
$ accent agent "List every page under /playground. For each page, give the title, the word count, and one sentence about what it contains. Do not edit anything." --max-steps 12 --max-seconds 300 --max-completion-tokens 4096
[tool] list_pages
[tool] get_page
[tool] get_page
[tool] get_page
[tool] get_page
[tool] get_page
[No answer: the model reached its completion limit before it wrote one. Run the goal again with a higher --max-completion-tokens (now 4096).]
[done]
# 65.8 s, which includes the time to load the model into memory
```

The model read all five pages. Then it thought for 38 seconds, used all
4,096 tokens of the limit, and stopped before it wrote a word.
`inkling-2-mini` thinks before it answers, at level `high` by default, and
Ollama counts the thinking tokens against the completion limit.

The agent checks why each completion stopped. When the model stops at the
limit with no text, the agent prints the note in square brackets instead
of an empty answer. The note goes to stdout, where the answer goes, and
the exit code is 0. A script must look for it (see
[chapter 7](/agent-inkling-2-mini/scripting)).

The same goal with the limit from the config:

```agent
#! inkling-2-mini · max_completion_tokens 16384 | 40.3 s | +full answer
$ accent agent "List every page under /playground. For each page, give the title, the word count, and one sentence about what it contains. Do not edit anything." --max-steps 12 --max-seconds 300
[tool] list_pages
[tool] get_page
[tool] get_page
[tool] get_page
[tool] get_page
[tool] get_page
[tool] get_computed
[tool] get_computed
[tool] get_computed
[tool] get_computed
[tool] get_computed
Here's what's under /playground — word counts are approximate (body text, counting headings and list items, excluding the section marker and code fence):

| Page | Title | Word count | What it contains |
|---|---|---|---|
| /playground | Playground | ~45 | Intro to the playground: explains the pages describe the made-up Quillby app, contain deliberate mistakes, and how to reset them with `git restore content/03.playground`. |
| /playground/faq | Frequently asked questions | ~86 | Five Q&A entries about the Free/Pro/Team plans: notebook counts, Pro pricing, offline-sync device limits, version-history retention, and notebook sharing. |
…
No edits made. Note that the pages contain known deliberate inconsistencies (e.g., Pro listed as $8/month in the FAQ vs. $6/month in Pricing, and offline sync described as "up to 3 devices" in the FAQ vs. "up to 5 devices" in the release notes and pricing), but I have not changed anything.
[done]
```

The model also saw some of the planted contradictions, which the goal did
not ask for. [Chapter 2](/agent-inkling-2-mini/read-only) asks for them directly.
The word counts are estimates. No tool gives a word count, so the model
counted for itself and marked each number with `~`.

> [!IMPORTANT]
> With a thinking model, set `max_completion_tokens: 16384` in the agent
> block. A `[No answer: …]` note means that the model used up the limit
> while it was thinking.

## What the stream shows

The agent asks the model for a stream, so the text comes on the screen as
the model writes it. The thinking does not come on the screen. In the
second session, the last turn thought for 25 seconds with no output. Then
the table came in about 5 seconds.

So a pause with no output is normal for a thinking model. Wait for it, or
stop the session with Ctrl-C. To get each turn only when it is complete,
pass `--no-stream`, or set `stream: false` in the agent block.

## Put the site under git

Do this before the first session that can write:

```bash
git init
git add -A
git commit -m "before the agent"
```

The approval prompt shows the diff of each write before it happens (see
[chapter 3](/agent-inkling-2-mini/first-edit)). Git does the rest:

- `git diff` shows all that a session wrote, in one place.
- `git restore <path>` takes back a write that you approved and do not
  want.
- A branch holds a batch of agent work for review (see
  [chapter 7](/agent-inkling-2-mini/scripting)).

This site is already a git repository. That is why each chapter can tell
you to run `git restore content/03.playground`.

## Which model?

The same two goals ran with both models on the practice pages, each model
already in memory: the inventory above, and "Make every heading of
/playground/release-notes use sentence case. Change nothing else."

| | `inkling-2-mini` | `gemma4:31b-it-q8_0` |
|---|---|---|
| Size on disk | 20 GB | 33 GB |
| Thinking | 7 levels, default `high` | on or off |
| Inventory | 40.3 s, 11 tool calls | 32.2 s, 6 tool calls |
| Completion tokens for the inventory | 4,186 | 462 |
| Heading change | 13.9 s | 39.6 s |
| Approval prompts for the change | 1 | 1 |
| Result of the change | identical | identical |

Both models made byte-identical edits with one prompt. `gemma4` was
faster on the inventory, because `inkling-2-mini` thought for about 4,000
tokens. `inkling-2-mini` was faster on the edit, and its inventory was
more careful: it marked each word count as an estimate and named the
contradictions that it saw. `gemma4` gave its word counts as exact
numbers.

To try the other model, change only the model:

```bash
accent agent "List every page under /playground. Do not edit anything." --model gemma4:31b-it-q8_0
```
