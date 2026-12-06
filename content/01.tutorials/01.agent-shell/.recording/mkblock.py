"""Print a recorded session as the body of an ```agent block.

Usage: python3 mkblock.py DIR NAME

DIR is the folder of the raw recordings, such as recordings/agent-shell.

- The command comes from N.timing.json, with the goal in double quotes and
  without the proxy --endpoint and the per-test --session-log.
- Log lines (a timestamp and a level) are left out.
- A `[thought] N s` line with N under MIN_THOUGHT (default 5) is left out,
  also when it landed inside a line of the model's text.
- The local path of the worktree shows as /path/to/accent-ai-tutorials.
- A `[done]` that the stream put at the end of a text line goes on a line
  of its own.
- The last line is a stats hint: time, prompts, tools, exit.
"""
import json, os, re, shlex, subprocess, sys

D, N = sys.argv[1], sys.argv[2]
MIN_THOUGHT = int(os.environ.get("MIN_THOUGHT", "5"))
t = json.load(open(os.path.join(D, N + ".timing.json")))
# The checkout that the session ran in: its path shows as /path/to/accent-ai-tutorials.
W = os.environ.get("RECORD_ROOT") or subprocess.run(
    ["git", "-C", os.path.dirname(os.path.abspath(__file__)), "rev-parse", "--show-toplevel"],
    capture_output=True, text=True, check=True).stdout.strip()

cmd = list(t["cmd"])
out, i = [], 0
while i < len(cmd):
    a = cmd[i]
    if a == "--endpoint" or (a == "--session-log" and cmd[i + 1].startswith("logs/rec-")):
        i += 2
        continue
    out.append(a)
    i += 1
if out[:2] == ["accent", "agent"]:
    line = 'accent agent "' + out[2] + '" ' + " ".join(out[3:])
elif out[:2] == ["python3", "tools/approve-all.py"]:
    line = 'python3 tools/approve-all.py "' + out[2] + '" ' + " ".join(out[3:])
else:
    line = " ".join(shlex.quote(x) for x in out)
print("$ " + line.strip())

LOG = re.compile(r"^\d{4}-\d\d-\d\dT[\d:.]+Z\s+(INFO|WARN|DEBUG|ERROR)\b")
text = "".join(json.loads(l)["x"] for l in open(os.path.join(D, N + ".events.jsonl")))
text = text.replace(W + "/./", "/path/to/accent-ai-tutorials/").replace(W, "/path/to/accent-ai-tutorials")
text = re.sub(r"(?<=\S)\[done\]", "\n[done]", text)
# A short `[thought]` line from stderr can land inside a line of the model's
# text, which arrives on stdout. Drop it there too; keep a long one on a line
# of its own.
text = re.sub(r"(?<=[^\n])\[thought\] (\d+) s\n",
              lambda m: "" if int(m.group(1)) < MIN_THOUGHT else f"\n[thought] {m.group(1)} s\n", text)
THOUGHT = re.compile(r"^\[thought\] (\d+) s$")
for l in text.split("\n"):
    if LOG.match(l):
        continue
    m = THOUGHT.match(l)
    if m and int(m.group(1)) < MIN_THOUGHT:
        continue
    print(l)
print(f"#= {t['total_s']} s | prompts {t['prompts']} | tools {t['tools']} | exit {t['exit']}"
      f"{' | KILLED' if t['killed'] else ''} | replies {t['replies']}")
