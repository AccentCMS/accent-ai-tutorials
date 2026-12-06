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
#! inkling-2-mini · first session | 77.8 s | 69 s of thinking | +full answer
$ accent agent "List every page under /tutorials/agent-shell/playground. For each page, give the title, the word count, and one sentence about what it contains. Do not edit anything." --max-steps 12 --max-seconds 300
[tool] list_pages
[tool] get_page
[tool] get_page
[tool] get_page
[tool] get_page
[tool] get_page
[thought] 69 s
Here are all five pages under `/tutorials/agent-shell/playground` (word counts are whitespace-separated tokens in the body, including markdown markers and the code block, so they're approximate):

| Page | Title | ~Words | What it contains |
|---|---|---|---|
| /tutorials/agent-shell/playground | Playground | ~38 | The index page for the tutorial's practice pages — explains that the pages contain deliberate mistakes (spelling, inconsistent headings, contradictory facts) and shows the `git restore` command to reset them. |
| /tutorials/agent-shell/playground/faq | Frequently asked questions | ~91 | Short Q&A answers about the Quillby Free/Pro/Team plans: notebook limits, Pro pricing, offline sync device counts, version history retention, and notebook sharing. |
| /tutorials/agent-shell/playground/pricing | Pricing | ~56 | Feature lists for three plans — Free (3 notebooks, 1 device, offline sync), Pro ($6/month, unlimited notebooks, up to 5 devices, 30-day history), and Team ($10/user/month, shared notebooks, 1-year history, priority support). |
| /tutorials/agent-shell/playground/release-notes | Quillby 2.4 release notes | ~161 | The Quillby 2.4 changelog: new features (offline sync, editor toolbar, separate work/home notebooks), three bug fixes, and a known-issues note about Android tablets. |
| /tutorials/agent-shell/playground/team | Meet the team | ~43 | Team intro (six people in Zurich and Lisbon) plus a named `contact` section describing how to reach support via the app's Help menu, with a one-working-day response promise. |

Note: these figures count raw body tokens (including headings, list markers, and code fences), so treat them as approximate rather than a polished word count. Nothing was edited.
[done]
```

The model read the five pages with six tool calls in about two seconds.
Then it thought for 69 seconds before it wrote a word, and the table came
in about six seconds. This run was the slowest of the three in
[Which model?](#which-model). The word counts are estimates. No tool gives
a word count, so the model counted for itself and marked each number with
`~`.

## What you see while the model thinks

`inkling-2-mini` thinks before each tool call and each answer, at level
`high` by default. In a terminal, the agent shows one line on stderr that
counts the seconds:

```text
[thinking] 18 s
```

The line goes away when the model writes text or calls a tool. When
stderr is not a terminal, for example a log file, the agent writes one
line when the thinking ends: `[thought] 69 s`. The recordings in this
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
ten times for this guide. In the six runs with the limit of 16384 from
the config, the last turn used 3,028 to 7,714 completion tokens, and
three of the six used more than 4,096. The other four runs had the
default limit. One of them used all 4,096 tokens: its answer stopped in
the middle, the agent wrote
`[note] The answer stops here: the model reached its completion limit.`,
and it exited with code 4.

With less room, the model uses up the limit before it writes a word. This
recording sets the limit to 1,024 tokens, so that it happens each time:

```agent
#! inkling-2-mini · completion limit 1024 | 16.3 s | !no answer · exit code 3
$ accent agent "List every page under /tutorials/agent-shell/playground. For each page, give the title, the word count, and one sentence about what it contains. Do not edit anything." --max-steps 12 --max-seconds 300 --max-completion-tokens 1024
[tool] list_pages
[tool] get_page
[tool] get_page
[tool] get_page
[tool] get_page
[tool] get_page
[thought] 9 s
[note] No answer: the model reached its completion limit before it wrote one. Run the goal again with a higher --max-completion-tokens (now 1024).
[done]
# exit code 3, and nothing on stdout
```

The model thought for 9 seconds, used all 1,024 tokens, and stopped
before it wrote a word. The agent checks why each turn stopped. It writes
the note to stderr after `[note]`, leaves stdout empty, and exits with
code 3. A script can check the code ([chapter 7](/tutorials/agent-shell/scripting)
lists all of them).

> [!IMPORTANT]
> With a thinking model, set `max_completion_tokens: 16384` in the agent
> block. A `[note] No answer: …` line and the exit code 3 mean that the
> model used up the limit while it was thinking. `[note] The answer stops
> here: …` and the exit code 4 mean that it used up the limit while it
> wrote the answer.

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
| the default of the model | 38.4 to 77.8 s, 3,808 to 8,025 tokens | 58.6 to 156.2 s, 952 to 2,868 tokens |
| `low` | **14.1 s, 996 tokens** | 181.0 s, 3,339 tokens |
| `none` | 32.7 s, 3,089 tokens, no `[thought]` line | 28.9 s, 305 tokens |

- **`low` helped `inkling-2-mini`.** Each run at `low` used fewer tokens
  than each run at the default. The run in the table thought for
  4 seconds and was the fastest inventory of all. A second run at `low`
  with the default limit of 4,096 used 2,289 tokens in its last turn and
  answered in 26.8 seconds.
- **`none` did not stop the thinking of `inkling-2-mini`.** Ollama sent no
  thinking, but the last turn used 2,823 tokens for an answer of about
  1,400 characters, and it was silent for 25 seconds before its first
  word. With no thinking to count, the agent showed no counter. Use `low`
  for this model.
- **`none` turned off the thinking of `gemma4`.** The inventory took
  28.9 seconds instead of one to two and a half minutes, and the answer
  had all five pages. `low` did not help this model, which knows only
  thinking on or off: it took 181 seconds.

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
| Inventory, three runs | 38.4 to 77.8 s | 58.6 to 156.2 s |
| Completion tokens for the inventory | 3,808 to 8,025 | 952 to 2,868 |
| Speed of the last turn | about 100 tokens a second | about 17 tokens a second |
| Word counts | marked as estimates with `~` | given as exact numbers |
| Heading change | 18.9 s | 51.1 s |
| Approval prompts for the change | 1 | 1 |
| Result of the change | the two headings | the two headings, and one blank line removed |
| Inventory at `--reasoning-effort none` | 32.7 s, still thinking | 28.9 s, no thinking |

Both models changed the same two headings with one prompt. `gemma4` also
removed the blank line after the frontmatter, which the goal did not ask
for: read the diff with each model. `gemma4` writes about six times more
slowly on this machine, so `inkling-2-mini` was faster on the heading
change and in most inventories, even though it thought for more tokens.
But its slowest inventory (77.8 s) took longer than the fastest of
`gemma4` (58.6 s). `gemma4` gave its word counts as exact numbers, but
they changed from run to run: from 38 to 52 words for the pricing page.

The times also changed from run to run with the same model: the slowest
inventory of `inkling-2-mini` took about twice as long as its fastest,
and the slowest of `gemma4` almost three times as long as its fastest.
Run a goal more than once before you compare two models.

To try the other model, change only the model:

```bash
accent agent "List every page under /tutorials/agent-shell/playground. Do not edit anything." --model gemma4:31b-it-q8_0 --reasoning-effort none
```
