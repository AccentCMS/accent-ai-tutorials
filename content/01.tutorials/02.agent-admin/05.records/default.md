---
title: What the admin records
nav_title: What the admin records
template: chapter
chapter: 5
minutes: 5
lead: Each approved write adds a line to the audit log. Each run writes a session log with every turn of the model. Roles limit what the agent can do, but only in production.
learn:
  - What the audit log keeps, and what it leaves out
  - Where the session logs are, and what they add
  - How much of the budget the recorded sessions used
  - What the roles author and publisher change, and which license they need
aliases: ["/agent-admin-chat/records/"]
---

## The audit log

The admin writes one JSON line for each change to a page, to
`content/.admin/audit.log`. The eleven recorded sessions approved eight
writes. After them, the log had eight lines:

```bash
cat content/.admin/audit.log
```

```json
{"ts":"2026-12-06T15:02:32.943399+00:00","actor":"agent","action":"update_body","path":"/tutorials/agent-admin/playground/release-notes","fields":["body"]}
{"ts":"2026-12-06T15:03:26.241530+00:00","actor":"agent","action":"update_body","path":"/tutorials/agent-admin/playground/release-notes","fields":["body"]}
{"ts":"2026-12-06T15:05:30.775178+00:00","actor":"agent","action":"update_body","path":"/tutorials/agent-admin/playground/faq","fields":["body"]}
…
{"ts":"2026-12-06T15:11:10.544289+00:00","actor":"agent","action":"update_body","path":"/tutorials/agent-admin/playground/pricing","fields":["body"]}
```

| Field | Meaning |
|---|---|
| `ts` | When the write happened, in UTC |
| `actor` | `agent` for a write from the chat panel. `admin` for a save in the page editor |
| `action` | The tool: `update_body` or `update_frontmatter`. A save in the editor is `update_page` |
| `path` | The page |
| `fields` | What changed. A save in the editor lists every field of the form |

The audit log does **not** keep:

- the goal, the diff, or the text of the page,
- a denied write, or a write that you put off with **Later**,
- the reads.

It tells you who changed which page and when. For the change itself,
use `git diff`. `.gitignore` already has `.admin/`, so the log does not
go into git. Set `admin.audit_log_path` in `config.yaml` to write it to
another place.

## The session logs

Each run of the chat panel also writes a session log: one JSON line for
each turn of the model and for each tool call, with the tool results.
In `0.30.0-rc.3`, with `accent serve` started in the site directory, the
files go to the temp folder of the system, not to the site:

```bash
ls "${TMPDIR:-/tmp}/.agent-sessions"
```

```text
session-20261206T150127.842Z-1.jsonl
session-20261206T150156.275Z-2.jsonl
…
session-20261206T151101.777Z-10.jsonl
```

The name has the start time in UTC and the number of the run since the
server started. The session log has what the panel does not show: the
arguments of each tool call, the tool results, the tokens of each turn,
and your denial reason. This line is the denial of
[chapter 4](/tutorials/agent-admin/steer-deny-later/), shortened:

```json
{"message":{"role":"tool","content":"denied by the user: Keep the yearly price. Pro costs $60 per year.","tool_call_id":"call_xsffqhxh"},"call":{"id":"call_xsffqhxh","name":"update_body",…}}
```

The goal is not a line of its own. Keep your goals in a note if you need
them later. The temp folder is cleaned by the system, so copy a session
log that you want to keep.

## The budget of the recorded sessions

The session logs give the tokens and the steps of each run. A step is
one tool call. In the logs, a denied write did not count as a step:

| Session | Chapter | Steps | Tokens |
|---|---|---|---|
| Compare two pages | 2 | 2 | 3,859 |
| Fix six spelling mistakes | 3 | 2 | 6,555 |
| Deny with a reason, then approve | 4 | 4 | 11,596 |
| Steer, Later, two writes | 4 | 5 | 15,376 |
| Answer a question | 4 | 5 | 11,132 |
| The new run after a reply | 4 | 10 | 30,866 |

Each run of the chat panel can use 25 steps, 200,000 tokens and
15 minutes. The largest recorded run used 10 steps and 30,866 tokens:
the run that did not know the goal and read seven pages to find it.

## Roles: only in production

The admin knows three roles. Set the role with `server.role` in
`config.yaml`:

| Role | What the agent can do |
|---|---|
| `developer` | Every write, after your approval. Also publish, unpublish and move a page |
| `author` | Writes after your approval. A publish, unpublish or move is refused without a dialog |
| `publisher` | Reads only. Each write is refused without a dialog |

The role applies only with `accent serve --production`, and production
needs a **Standard** or **Pro** key. With Core+, the admin runs on
`accent serve`, and the role is always `developer`. Every session in this
tutorial ran as `developer`.

In production, with the role `author`, `git.enabled: true` and a git
repository, each write also makes a git commit. On `accent serve`,
nothing is committed. Commit your work yourself.
