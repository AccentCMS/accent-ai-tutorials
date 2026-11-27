"""Run `accent agent` and approve every write it asks for.

Use it only on a git branch that you review before you merge:

    git switch -c agent/my-change
    python3 tools/approve-all.py "<goal>" --max-steps 8
    git diff main

Arguments after the goal go to `accent agent` unchanged. The script prints
the session as the terminal shows it, with each reply that it types.
"""
import re
import subprocess
import sys

if len(sys.argv) < 2:
    sys.exit(__doc__)

cmd = ["accent", "agent", sys.argv[1], *sys.argv[2:]]
proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                        stderr=subprocess.STDOUT, text=True, bufsize=1)
for line in proc.stdout:
    print(line, end="", flush=True)
    found = re.search(r"reply with: approve (\S+)", line)
    if found:
        reply = f"approve {found.group(1)}"
        print(reply, flush=True)
        proc.stdin.write(reply + "\n")
        proc.stdin.flush()
    if line.startswith("[done]"):
        proc.stdin.close()
        break
sys.exit(proc.wait())
