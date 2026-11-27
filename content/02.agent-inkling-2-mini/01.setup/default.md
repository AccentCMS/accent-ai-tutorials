---
title: Connect a local model
nav_title: Connect a local model
template: chapter
chapter: 1
minutes: 10
lead: Three lines of config connect accent agent to Ollama. One flag decides whether a thinking model gives you an answer or nothing.
learn:
  - The agent block for Ollama, and the three details that matter
  - Why a thinking model needs a larger completion limit
  - Why git comes before the first session
  - How inkling-2-mini and gemma4 compare on the same edit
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
reason for the flag in the next section but one.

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
```

{% /tab %}
{% tab label="Flags only" %}

```bash
accent agent "List every page. Do not edit anything." \
  --provider openai \
  --endpoint http://127.0.0.1:11434 \
  --model inkling-2-mini
```

A flag always overrides the config value. Use `--model` to try another
model without a change to the file.

{% /tab %}
{% /tabs %}

Three details cause most setup failures:

| Setting | Use | Not |
|---|---|---|
| `provider` | `openai` | `ollama`. The agent has two providers: `openai` and `anthropic`. |
| `endpoint` | `http://127.0.0.1:11434` | `…/v1`. The agent adds `/v1/chat/completions` itself. |
| API key | none | A local endpoint needs no key. For a remote one, set `ACCENTCMS_AGENT_API_KEY`. The agent never reads `OPENAI_API_KEY`. |

## The first session, and an empty answer

The first recorded session asked for a simple inventory. The model read all
five pages. Then it answered with nothing:

```agent
#! inkling-2-mini · default completion limit | 86.9 s | !empty answer
$ accent agent "List every page under /playground. For each page, give the title, the word count, and one sentence about what it contains. Do not edit anything." --max-steps 12 --max-seconds 300
[tool] list_pages
[tool] get_page
[tool] get_page
[tool] get_page
[tool] get_page
[tool] get_page

[done] 
# 86.9 s, which includes the time to load the model into memory
```

The session log shows why. The last turn used 6,067 tokens and returned no
text. `inkling-2-mini` thinks before it answers, at level `high` by
default. Ollama counts the thinking tokens against the completion limit.
The agent's default limit is 4,096 tokens for each completion.

A direct request to Ollama shows the mechanism. With a limit of 60 tokens,
the model spent all of them on thinking:

```text
finish_reason: length
content: ''
reasoning chars: 232
```

The agent does not check `finish_reason`. A completion that stops at the
limit, with no text and no tool call, looks like a final answer. The
session ends with `[done]` and nothing after it.

The same goal with a larger limit:

```agent
#! inkling-2-mini · --max-completion-tokens 16384 | 103.6 s | +full answer
$ accent agent "List every page under /playground. For each page, give the title, the word count, and one sentence about what it contains. Do not edit anything." --max-steps 12 --max-seconds 300 --max-completion-tokens 16384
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
Here's the full inventory of `/playground` (read-only, nothing edited):

| Page | Title | Word count* | What it contains |
|---|---|---|---|
| /playground | Playground | ~47 | A note explaining that the pages under it are practice material for a made-up app ("Quillby"), full of deliberate mistakes, plus the `git restore content/03.playground` command to reset them. |
| /playground/faq | Frequently asked questions | ~91 | A Q&A covering Free plan notebook count, Pro pricing, offline-sync device limits, version-history retention, and notebook sharing. |
…
Worth flagging since you didn't ask for fixes: the pages deliberately contradict each other — e.g., FAQ says Free includes 5 notebooks vs. Pricing's 3; Pro costs $8/mo in FAQ vs. $6/mo in Pricing; offline sync on 3 devices in FAQ vs. 5 in Pricing and release notes; and "known issues" heading is lowercase while other headings are title case. Per your instruction, I've left all of it untouched.
[done] Here's the full inventory of `/playground` (read-only, nothing edited):
```

The model also found the planted contradictions, which the goal did not
ask for. Chapter 2 asks for them directly.

> [!IMPORTANT]
> With a thinking model, always pass `--max-completion-tokens 16384`. An
> empty `[done]` line means that the model used up the limit while it was
> thinking. Run the session again with the larger limit.

## Put the site under git

Do this before the first session that can write:

```bash
git init
git add -A
git commit -m "before the agent"
```

The CLI does not show you the change that you approve. The approval prompt
shows only a call ID (see [chapter 4](/agent-inkling-2-mini/steer-and-deny)). Git fills
that gap:

- `git diff` shows exactly what the agent wrote.
- `git restore <path>` takes back a bad write.
- A branch holds a batch of agent work for review (see
  [chapter 7](/agent-inkling-2-mini/scripting)).

This site is already a git repository. That is why each chapter can tell
you to run `git restore content/03.playground`.

## Which model?

Before this guide, the same two sessions ran with both models on the
`starter` site: a read-only question, and one heading rename.

| | `inkling-2-mini` | `gemma4:31b-it-q8_0` |
|---|---|---|
| Size on disk | 20 GB | 33 GB |
| Thinking | 7 levels, default `high` | on or off |
| Read-only session | 7 s | 29 s |
| Heading rename | 35 s | 67 s |
| Approval prompts for the rename | 3 | 1 |
| Tokens | about twice as many | about half |
| Result of the rename | identical | identical |

Both models made byte-identical edits. `inkling-2-mini` is faster.
`gemma4` asks for fewer approvals, because it does not preview each write
first. Chapter 3 shows how to remove the extra prompts from `inkling-2-mini`.

To try the other model, change only the model:

```bash
accent agent "List every page under /playground. Do not edit anything." --model gemma4:31b-it-q8_0
```
