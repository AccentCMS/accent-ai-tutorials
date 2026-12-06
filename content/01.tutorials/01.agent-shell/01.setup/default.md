---
title: Connect a local model
nav_title: Connect a local model
template: chapter
chapter: 1
minutes: 12
lead: Four lines of config connect accent agent to Ollama. A fifth gives a thinking model room to think. One flag can make it think less.
learn:
  - The agent block for Ollama, and the details that matter
  - What you see while a thinking model thinks
  - Why a thinking model needs a larger completion limit
  - How the reasoning effort changed the time of each model
  - Why git comes before the first session
  - How inkling-2-mini and gemma4 compare on the same goals
menu:
  order: 1
aliases: ["/agent-inkling-2-mini/setup/"]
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
reason for the last line of the config in the next section. The levels
are the values of `--reasoning-effort` that the model knows, such as `low`
or `none` (see [Think less](#think-less)).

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
| `max_completion_tokens` | `16384` for a thinking model | The default, 4096. [The completion limit](#the-completion-limit) shows why. |

## The first session

The first session asks for a simple inventory:

```agent
#! inkling-2-mini · first session | 33.9 s | 26 s of thinking | +full answer
$ accent agent "List every page under /playground. For each page, give the title, the word count, and one sentence about what it contains. Do not edit anything." --max-steps 12 --max-seconds 300
[tool] list_pages
[tool] get_page
[tool] get_page
[tool] get_page
[tool] get_page
[tool] get_page
[thought] 26 s
Here's the rundown of the five pages under /playground. Word counts are my manual count of the body text (excluding frontmatter and section markers), so treat them as approximate.

**/playground — "Playground" — ~45 words**
An overview page explaining that the playground holds practice pages for the tutorials (deliberately containing spelling errors and contradictions) and how to reset them with `git restore content/03.playground`.

**/playground/faq — "Frequently asked questions" — ~86 words**
Five short FAQ answers covering Free plan notebook count, Pro pricing, offline sync device limits, version-history retention, and notebook sharing.

**/playground/pricing — "Pricing" — ~42 words**
A three-tier pricing table (Free, Pro at $6/month, Team at $10/user/month) listing features like notebooks, devices, offline sync, and version history.

**/playground/release-notes — "Quillby 2.4 release notes" — ~151 words**
Release notes for Quillby 2.4 describing new features (offline sync, editor toolbar, separate notebooks), bug fixes, and known issues — and sprinkled with typos (e.g. "recieved", "availible", "Seperate").

**/playground/team — "Meet the team" — ~40 words**
A short team intro (six people in Zurich and Lisbon) plus a named "contact" section explaining how to reach support from the app.

Note that the FAQ and pricing pages already disagree with each other (e.g. Free plan: 5 vs. 3 notebooks; Pro: $8/month vs. $6/month; offline sync on 3 vs. 5 devices), which is expected — these are the deliberate errors the tutorials target. I haven't edited anything.
[done]
```

The model read the five pages with six tool calls in about two seconds.
Then it thought for 26 seconds before it wrote a word, and the list came
in about five seconds. The word counts are estimates. No tool gives a word
count, so the model counted for itself and marked each number with `~`.

## What you see while the model thinks

`inkling-2-mini` thinks before each tool call and each answer, at level
`high` by default. In a terminal, the agent shows one line on stderr that
counts the seconds:

```text
[thinking] 18 s
```

The line goes away when the model writes text or calls a tool. When
stderr is not a terminal, for example a log file, the agent writes one
line when the thinking ends: `[thought] 26 s`. The recordings in this
guide ran with stderr in a file, so they show the `[thought]` lines of
5 seconds or more.

The thinking text itself does not show. To read it, add
`--show-thinking`: the text goes to stderr as it arrives. It never goes to
stdout, into the history of the session, or into the session log.

The answer comes on the screen as the model writes it. To get each turn
only when it is complete, pass `--no-stream`, or set `stream: false` in
the agent block.

## The completion limit

Ollama counts the thinking tokens against the completion limit of each
turn. The default limit of the agent is 4,096 tokens. The inventory ran
ten times for this guide. The last turn used 2,675 to 5,578 completion
tokens, and two of the ten runs used more than 4,096. At the default
limit, these two runs would end with no answer.

This recording sets the limit to 1,024 tokens, so that it happens each
time:

```agent
#! inkling-2-mini · completion limit 1024 | 16.8 s | !no answer · exit code 3
$ accent agent "List every page under /playground. For each page, give the title, the word count, and one sentence about what it contains. Do not edit anything." --max-steps 12 --max-seconds 300 --max-completion-tokens 1024
[tool] list_pages
[tool] get_page
[tool] get_page
[tool] get_page
[tool] get_page
[tool] get_page
[thought] 10 s
[note] No answer: the model reached its completion limit before it wrote one. Run the goal again with a higher --max-completion-tokens (now 1024).
[done]
# exit code 3, and nothing on stdout
```

The model thought for 10 seconds, used all 1,024 tokens, and stopped
before it wrote a word. The agent checks why each turn stopped. It writes
the note to stderr after `[note]`, leaves stdout empty, and exits with
code 3. A script can check the code ([chapter 7](/tutorials/agent-shell/scripting)
lists all of them).

> [!IMPORTANT]
> With a thinking model, set `max_completion_tokens: 16384` in the agent
> block. A `[note] No answer: …` line and the exit code 3 mean that the
> model used up the limit while it was thinking.

## Think less

`--reasoning-effort` tells a thinking model how much to think before each
step. The agent sends the value to Ollama as `reasoning_effort`, and the
model must know it: `ollama show` lists the levels. Set it for all
sessions in the agent block:

```yaml
agent:
  llm:
    reasoning_effort: low
```

The inventory ran with each level and both models. The default rows are
three runs; the other rows are one run each:

| Effort | `inkling-2-mini` | `gemma4:31b-it-q8_0` |
|---|---|---|
| the default of the model | 31.0 to 57.4 s, 2,948 to 5,834 tokens | 95.8 to 165.6 s, 1,701 to 3,064 tokens |
| `low` | 29.3 s, 2,235 tokens | 241.7 s, 4,559 tokens |
| `none` | 31.0 s, 2,746 tokens, no `[thought]` line | **23.6 s, 262 tokens** |

- **`low` helped `inkling-2-mini`.** Each run at `low` used fewer tokens
  than each run at the default. A second run at `low` with the default
  limit of 4,096 used 1,840 tokens in its last turn and answered in
  21.7 seconds.
- **`none` did not stop the thinking of `inkling-2-mini`.** Ollama sent no
  thinking, but the last turn used 2,510 tokens for an answer of about
  1,200 characters, and it was silent for 23 seconds before its first
  word. With no thinking to count, the agent showed no counter. Use `low`
  for this model.
- **`none` turned off the thinking of `gemma4`.** The inventory took
  23.6 seconds instead of one and a half to three minutes, and the answer
  had all five pages. `low` did not help this model, which knows only
  thinking on or off.

Keep `max_completion_tokens: 16384` also at a lower effort: a thinking
model can still think for thousands of tokens. The other recordings in
this guide use the default of the model.

## Put the site under git

Do this before the first session that can write:

```bash
git init
git add -A
git commit -m "before the agent"
```

The approval prompt shows the diff of each write before it happens (see
[chapter 3](/tutorials/agent-shell/first-edit)). Git does the rest:

- `git diff` shows all that a session wrote, in one place.
- `git restore <path>` takes back a write that you approved and do not
  want.
- A branch holds a batch of agent work for review (see
  [chapter 7](/tutorials/agent-shell/scripting)).

This site is already a git repository. That is why each chapter can tell
you to run `git restore content/01.tutorials/01.agent-shell/playground`.

## Which model?

The same two goals ran with both models on the practice pages, each model
already in memory: the inventory above, three times with each model, and
"Make every heading of /tutorials/agent-shell/playground/release-notes use sentence case. Change
nothing else."

| | `inkling-2-mini` | `gemma4:31b-it-q8_0` |
|---|---|---|
| Size on disk | 20 GB | 33 GB |
| Thinking | 7 levels, default `high` | on or off |
| Inventory, three runs | 31.0 to 57.4 s | 95.8 to 165.6 s |
| Completion tokens for the inventory | 2,948 to 5,834 | 1,701 to 3,064 |
| Speed of the last turn | about 100 tokens a second | about 18 tokens a second |
| Word counts | marked as estimates with `~` | given as exact numbers |
| Heading change | 12.7 s | 44.0 s |
| Approval prompts for the change | 1 | 1 |
| Result of the change | identical | identical |
| Inventory at `--reasoning-effort none` | 31.0 s, still thinking | 23.6 s, no thinking |

Both models made byte-identical edits with one prompt. At the default
effort, both thought for thousands of tokens before the inventory answer,
and `gemma4` writes them more than five times more slowly on this
machine, so `inkling-2-mini` was faster on both goals. With its thinking
off, `gemma4` was the fastest of all. `gemma4` gave its word counts as
exact numbers, but they changed from run to run: from 38 to 56 words for
the pricing page.

The times also changed from run to run with the same model: the slowest
inventory of `inkling-2-mini` took almost twice as long as the fastest.
Run a goal more than once before you compare two models.

To try the other model, change only the model:

```bash
accent agent "List every page under /tutorials/agent-shell/playground. Do not edit anything." --model gemma4:31b-it-q8_0 --reasoning-effort none
```
