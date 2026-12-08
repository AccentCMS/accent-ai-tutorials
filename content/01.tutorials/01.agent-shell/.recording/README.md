# Recording tutorial 1

These scripts recorded the sessions of tutorial 1. The site does not
publish this folder: Accent skips names that start with a dot.

| File | What it does |
|---|---|
| `record.py` | Runs the sessions of the tutorial, in order. Each session has its goal, its flags and the replies of the operator |
| `run_session.py` | Runs one session through a small proxy in front of Ollama. It types the replies, and it records the output, the timing and the model traffic |
| `mkblock.py` | Prints a recorded session as the body of an `agent` block. It shows the local path as `/path/to/accent-ai-tutorials` |
| `putblock.py` | Puts a block into a chapter, in place of the Nth `agent` block |
| `usage.py` | Prints the tokens of each model request of a session |
| `compare.py` | Compares a new recording with an older one, session by session |

## Record

You need Ollama on `http://127.0.0.1:11434` with `inkling-2-mini`, and
`gemma4:31b-it-q8_0` for the sessions that compare the two models. The
sessions 07c, 13c and 13d run `tools/approve-all.py`, so record on a
branch other than `main`.

```bash
python3 content/01.tutorials/01.agent-shell/.recording/record.py              # all sessions
python3 content/01.tutorials/01.agent-shell/.recording/record.py 03-spelling  # one session
```

**Commit your changes first.** Before each session, `record.py` runs
`git restore content/01.tutorials/01.agent-shell/playground`, which removes changes to the
practice pages that are not committed.

The raw recordings go to `recordings/agent-shell/` (ignored by git): for
each session, the output, the timing, the session events, the model
traffic and the diff of the practice pages. The session logs go to
`logs/`.

## Another model

Chapter 9 ran the sessions again with `qwen4:35b-a3b`. `RECORD_MODEL`
adds `--model` to each session and leaves out the sessions with `gemma4`.
Keep the recording in its own folder:

```bash
export RECORD_MODEL=qwen4:35b-a3b RECORD_OUT=recordings/agent-shell-qwen4
python3 content/01.tutorials/01.agent-shell/.recording/record.py
python3 content/01.tutorials/01.agent-shell/.recording/record.py \
  04a-take2 04a-take3 04a-take4 04a-take5 13a-take2 13a-take3 13a-take4 \
  16a-blank-line-deny 16b-blank-line-goal
python3 content/01.tutorials/01.agent-shell/.recording/compare.py \
  recordings/agent-shell recordings/agent-shell-qwen4
```

The named sessions run only when you name them: more takes of the
heading goal and the price goal, and two tries to keep the blank line
after the frontmatter.

## Put a session into a chapter

```bash
D=recordings/agent-shell
python3 content/01.tutorials/01.agent-shell/.recording/mkblock.py $D 03-spelling > /tmp/03.txt
python3 content/01.tutorials/01.agent-shell/.recording/putblock.py \
  content/01.tutorials/01.agent-shell/03.first-edit/default.md 1 \
  "#! inkling-2-mini · spelling fix | 13.2 s | 1 prompt | +6 fixes written" /tmp/03.txt
```

Read the block before you commit it. Write the times, the counts and the
quotes in the chapter text from the recording, not from memory. A model
gives a different answer each time, so a new recording can change what a
chapter must say.
