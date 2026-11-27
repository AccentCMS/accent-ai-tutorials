"""Run `accent agent` and approve every write it asks for.

Use it only on a git branch that you review before you merge:

    git switch -c agent/my-change
    python3 tools/approve-all.py "<goal>" --max-steps 8
    git diff main

The script refuses to run on main or master. Arguments after the goal go to
`accent agent` unchanged. The script prints the session as the terminal
shows it, with each reply that it types.

It answers only the agent's own `[approval needed]` lines on stderr. Text
from the model (stdout) that looks like a prompt is never answered.
"""
import re
import subprocess
import sys
import threading

if len(sys.argv) < 2:
    sys.exit(__doc__)

branch = subprocess.run(["git", "branch", "--show-current"], capture_output=True, text=True).stdout.strip()
if branch in ("", "main", "master"):
    sys.exit(f"approve-all: refusing to run on {branch or 'a detached HEAD'}. "
             "Switch to an agent branch first: git switch -c agent/<task>")

PROMPT = re.compile(r"^\[approval needed\] reply with: approve (\S+)  \|  deny ")

cmd = ["accent", "agent", sys.argv[1], *sys.argv[2:]]
proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                        stderr=subprocess.PIPE, text=True, bufsize=1)


def pump_stdout():
    for line in proc.stdout:
        print(line, end="", flush=True)


threading.Thread(target=pump_stdout, daemon=True).start()
for line in proc.stderr:
    print(line, end="", file=sys.stderr, flush=True)
    found = PROMPT.match(line)
    if found:
        reply = f"approve {found.group(1)}"
        print(reply, file=sys.stderr, flush=True)
        proc.stdin.write(reply + "\n")
        proc.stdin.flush()
    if line.startswith("[done]"):
        proc.stdin.close()
        break
sys.exit(proc.wait())
