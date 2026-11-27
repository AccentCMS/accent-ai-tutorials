---
title: Cheat sheet
nav_title: Cheat sheet
template: chapter
chapter: 9
minutes: 2
lead: Everything from the eight chapters on one page.
menu:
  order: 9
---

## Setup

```yaml
# config.yaml
agent:
  llm:
    provider: openai                  # not "ollama"
    endpoint: http://127.0.0.1:11434  # no /v1
    model: inkling-2-mini             # override with --model
```

```bash
git init && git add -A && git commit -m "before the agent"
```

## Flags for a local model

```bash
accent agent "<goal>" \
  --max-steps 10 \
  --max-seconds 300 \
  --max-completion-tokens 16384 \
  --session-log logs/<task>.jsonl
```

| Flag | Default | Use |
|---|---|---|
| `--max-completion-tokens` | 4096 | 16384 for a thinking model, or the answer can be empty |
| `--max-steps` | 25 | 8 to 12; 2 for a plan only |
| `--max-seconds` | 900 | 300; also limits your time at a prompt |
| `--session-log` | `.agent-session.jsonl` | One file for each task |
| `--resume` | off | Same goal, same log, after a crash |
| `--model` | config | Try another model for one session |

## At a prompt

| Type | Effect |
|---|---|
| `approve <id>` | Run the call |
| `deny <id> <reason>` | Skip it; the model reads the reason |
| any other text | Skip it; the model reads your text as a new instruction |

## Goal template

```text
<Change> in <URL>. Change nothing else.
Call update_body once with dry_run set to false.
Do not preview: I review the change with git diff after you write it.
```

```text
<Question> about <URLs>. <Form of the answer>. Do not edit anything.
```

## Recipes

```bash
# Audit, guaranteed read-only
accent agent "Compare /a and /b. List every fact on which they disagree. Quote each sentence. Do not edit anything." \
  --max-completion-tokens 16384 </dev/null
```

```bash
# Review an edit, then keep or undo it
git diff --word-diff content/
git commit -am "…"           # keep
git restore content/         # undo
```

```bash
# Agent text into frontmatter
LEAD=$(accent agent "Suggest a lead for /page. One sentence. Answer with the sentence only. Do not edit anything." \
  --max-completion-tokens 16384 2>&1 >/dev/null </dev/null | sed -n 's/^\[done\] //p')
accent content update-frontmatter /page --set "lead=$LEAD" --dry-run
```

```bash
# Batch on a branch
git switch -c agent/<task>
python3 tools/approve-all.py "<goal>" --max-steps 8 --max-completion-tokens 16384
git diff main
```

```bash
# What did the session do?
jq -c 'select(.call) | {tool: .call.name, url: .call.arguments.url, dry_run: .call.arguments.dry_run}' logs/<task>.jsonl
```

```bash
# Pages that the agent must not edit
grep -rl -- '---section:' content
```

## Never forget

1. Git before the first write.
2. Read-only first.
3. The write-mode sentence for a local model.
4. `--max-completion-tokens 16384` for a thinking model.
5. Trust the diff, not the summary.
