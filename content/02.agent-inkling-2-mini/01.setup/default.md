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
#! inkling-2-mini · default completion limit | 55.3 s | !no answer
$ accent agent "List every page under /playground. For each page, give the title, the word count, and one sentence about what it contains. Do not edit anything." --max-steps 12 --max-seconds 300 --max-completion-tokens 4096
[tool] list_pages
[tool] get_page
[tool] get_page
[tool] get_page
[tool] get_page
[tool] get_page
[No answer: the model reached its completion limit before it wrote one. Run the goal again with a higher --max-completion-tokens (now 4096).]
[done]
# 55.3 s including the time to load the model into memory
```

The model read all five pages. Then it thought for 41 seconds, used all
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
#! inkling-2-mini · max_completion_tokens 16384 | 79.8 s | +full answer
$ accent agent "List every page under /playground. For each page, give the title, the word count, and one sentence about what it contains. Do not edit anything." --max-steps 12 --max-seconds 300
[tool] list_pages
[tool] get_page
[tool] get_page
[tool] get_page
[tool] get_page
[tool] get_page
Here are the five pages under /playground (word counts are approximate, counting prose tokens in the body and excluding markdown/heading/list markers):

1. **Playground** (`/playground`) — ~45 words
   Overview of the playground: it describes the Quillby practice pages, notes that they contain deliberate mistakes, and gives the `git restore content/03.playground` command to reset them.

2. **Frequently asked questions** (`/playground/faq`) — ~86 words
   Short Q&A covering Free plan notebook limits, Pro pricing, offline sync device limits, version history retention, and notebook sharing.

3. **Pricing** (`/playground/pricing`) — ~41 words
   Feature comparison for three plans — Free, Pro ($6/month) and Team ($10 per user per month) — with notebooks, devices, offline sync, version history and support.

4. **Quillby 2.4 release notes** (`/playground/release-notes`) — ~151 words
   Release announcement for Quillby 2.4 with new features (offline sync, editor toolbar, separate work/home notebooks), bug fixes, and a known issue on Android tablets.

5. **Meet the team** (`/playground/team`) — ~40 words
   Short intro to the six-person Zurich/Lisbon team plus a named `contact` section explaining how to reach support from the app.

Nothing was edited.
[done]
```

The last turn used 7,123 completion tokens, so the default limit of 4,096
was much too small. The word counts are estimates. No tool gives a word
count, so the model counted for itself and marked each number with `~`.

> [!IMPORTANT]
> With a thinking model, set `max_completion_tokens: 16384` in the agent
> block. A `[No answer: …]` note means that the model used up the limit
> while it was thinking.

## What the stream shows

The agent asks the model for a stream, so the text comes on the screen as
the model writes it. The thinking does not come on the screen. In the
second session, the last turn thought for 72 seconds with no output. Then
the list came in about 5 seconds.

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
already in memory: the inventory above, three times with each model, and
"Make every heading of /playground/release-notes use sentence case. Change
nothing else."

| | `inkling-2-mini` | `gemma4:31b-it-q8_0` |
|---|---|---|
| Size on disk | 20 GB | 33 GB |
| Thinking | 7 levels, default `high` | on or off |
| Inventory, three runs | 47.6 to 79.8 s | 161.4 to 215.6 s |
| Completion tokens for the inventory | 4,463 to 7,382 | 3,022 to 4,023 |
| Speed of the last turn | about 100 tokens a second | about 19 tokens a second |
| Word counts | marked as estimates with `~` | given as exact numbers |
| Heading change | 13.4 s | 34.9 s |
| Approval prompts for the change | 1 | 1 |
| Result of the change | identical | identical |

Both models made byte-identical edits with one prompt. Both thought for
thousands of tokens before the inventory answer, and `gemma4` writes them
about five times more slowly on this machine, so `inkling-2-mini` was
faster on both goals. `gemma4` gave its word counts as exact numbers, but
they changed from run to run: 42 and 52 words for the pricing page.

The times also changed from run to run with the same model: the slowest
inventory of `inkling-2-mini` took 1.7 times as long as the fastest. Run a
goal more than once before you compare two models.

To try the other model, change only the model:

```bash
accent agent "List every page under /playground. Do not edit anything." --model gemma4:31b-it-q8_0
```
