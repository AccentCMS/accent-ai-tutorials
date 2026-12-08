---
title: Cheat sheet
nav_title: Cheat sheet
template: chapter
chapter: 10
minutes: 2
lead: Everything from the nine chapters on one page.
menu:
  order: 10
aliases: ["/agent-inkling-2-mini/cheat-sheet/"]
---

## Setup

```yaml
# config.yaml
agent:
  llm:
    provider: openai                  # not "ollama"
    endpoint: http://127.0.0.1:11434  # no /v1
    model: inkling-2-mini             # override with --model
    max_completion_tokens: 16384      # for a thinking model
    # reasoning_effort: low           # think less; none for gemma4
```

```bash
git init && git add -A && git commit -m "before the agent"
```

## Flags for a local model

```bash
accent agent "<goal>" \
  --max-steps 10 \
  --max-seconds 300 \
  --session-log logs/<task>.jsonl
```

| Flag | Default | Use |
|---|---|---|
| `--max-completion-tokens` | the config, or 4096 | 16384 for a thinking model. Set it once in the config |
| `--max-steps` | 25 | 8 to 12; 2 for a plan only |
| `--max-seconds` | 900 | 300. It stops a turn that still runs, and it limits your time at a prompt |
| `--session-log` | `.agent-session.jsonl` | One file for each task |
| `--resume` | off | Same goal, same log, after a crash |
| `--model` | the config | Try another model for one session ([chapter 9](/tutorials/agent-shell/other-model/)) |
| `--reasoning-effort` | the level of the model | `low` for `inkling-2-mini`, `none` for `gemma4` |
| `--no-stream` | a stream | Show each turn only when it is complete |
| `--show-thinking` | off | Write the thinking text to stderr |
| `--no-ask` | off | No questions, for a script that answers only the approval prompts |

## At a prompt

The prompt shows the diff of the write. Read it, then type:

| Type | Effect |
|---|---|
| `approve <id>` | Run the call |
| `deny <id> <reason>` | Skip it; the model reads the reason |
| any other text | Skip it; the model reads your text as a new instruction |

At a `[question]`, type one line. It is the answer.

## Exit codes

| Code | Meaning |
|---|---|
| 0 | The model answered |
| 1 | An error, for example no such model |
| 3 | No answer: the completion limit is too small |
| 4 | A limit cut the answer |
| 5 | A budget ran out; stdout has the summary |

## Goal templates

```text
<Change> in <URL>. Change nothing else.
```

```text
<Question> about <URLs>. <Form of the answer>. Do not edit anything.
```

## Recipes

```bash
# Audit, guaranteed read-only
accent agent "Compare /a and /b. List every fact on which they disagree. Quote each sentence. Do not edit anything." </dev/null
```

```bash
# Review an edit, then keep or undo it
git diff --word-diff content/
git commit -am "…"           # keep
git restore content/         # undo
```

```bash
# Let the agent change a frontmatter field
accent agent "Set the frontmatter field lead of /page to a better lead: one sentence of at most 20 words. Change nothing else."
```

```bash
# Agent text into frontmatter, in a script
if LEAD=$(accent agent "Suggest a lead for /page. One sentence. Answer with the sentence only. Do not edit anything." \
    2>/dev/null </dev/null); then
  accent content update-frontmatter /page --set "lead=$LEAD" --dry-run
else
  echo "no lead (exit code $?)" >&2
fi
```

```bash
# Batch on a branch (the script adds --no-ask)
git switch -c agent/<task>
python3 tools/approve-all.py "<goal>" --max-steps 8
git diff main
```

```bash
# What did the session do? A denied call has its reason in "denied".
jq -c 'select(.call) | {tool: .call.name, url: .call.arguments.url, denied: .message.content}' logs/<task>.jsonl
```

## Never forget

1. Git before the first write.
2. Read-only first.
3. Read the diff at the prompt, and again in git.
4. `max_completion_tokens: 16384` for a thinking model.
5. Trust the diff, not the summary.
6. In a script, check the exit code, then read the answer.
7. With a new model, compare the `lines:` count at the prompt with the
   change that you expect.
