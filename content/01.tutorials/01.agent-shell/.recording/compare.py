"""Compare each session of a new recording with the same session of an older one.

Usage: python3 compare.py OLD_DIR NEW_DIR
"""
import json, os, sys

A, B = sys.argv[1], sys.argv[2]


def load(d, n):
    p = os.path.join(d, n + ".timing.json")
    if not os.path.exists(p):
        return None
    t = json.load(open(p))
    t["diff"] = open(os.path.join(d, n + ".diff")).read() if os.path.exists(os.path.join(d, n + ".diff")) else ""
    t["out"] = open(os.path.join(d, n + ".out"), errors="replace").read()
    t["err"] = open(os.path.join(d, n + ".err"), errors="replace").read()
    return t


names = sorted({f[:-12] for f in os.listdir(B) if f.endswith(".timing.json")})
for n in names:
    a, b = load(A, n), load(B, n)
    print(f"== {n}")
    if a:
        print(f"   old: {a['total_s']:7} s  tools {a['tools']:2}  prompts {a['prompts']}  exit {a['exit']}  diff {a['diff'].count(chr(10))} lines")
    print(f"   new: {b['total_s']:7} s  tools {b['tools']:2}  prompts {b['prompts']}  exit {b['exit']}  diff {b['diff'].count(chr(10))} lines"
          f"  first_stdout {b['first_stdout_s']}")
    for k in ("questions", "answers", "notes", "thought_s"):
        if b.get(k):
            print(f"   {k}: {b[k]}")
    if b.get("replies"):
        print(f"   replies: {b['replies']}")
    if a and a["diff"] == b["diff"]:
        print("   diff: same as old")
    elif a:
        print("   diff: CHANGED")
    if b["timed_out"] or b["killed"]:
        print(f"   timed_out {b['timed_out']} killed {b['killed']}")
    if "[No answer" in b["out"] or "[The answer" in b["out"] or "[note]" in b["out"]:
        print("   NOTE ON STDOUT")
