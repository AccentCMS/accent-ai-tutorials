"""Replace the Nth ```agent block (1-based) of FILE with a new block.

Usage: python3 putblock.py FILE N HEADER BLOCKFILE [KEEP]

BLOCKFILE is a mkblock output. Its last line (the #= stats hint) and
trailing blank lines are dropped. KEEP is a list of line ranges of the
block body to keep, such as "1-12,20-25"; a gap between two ranges
becomes a line with "…". Extra lines can be appended with
"+text" items in KEEP, such as "1-9,+# killed with SIGKILL".
"""
import re, sys
f, n, header, bf = sys.argv[1], int(sys.argv[2]), sys.argv[3], sys.argv[4]
keep = sys.argv[5] if len(sys.argv) > 5 else ""
lines = open(bf).read().split("\n")
while lines and (lines[-1] == "" or lines[-1].startswith("#= ")):
    lines.pop()
if keep:
    out, last = [], None
    for part in keep.split(","):
        if part.startswith("+"):
            out.append(part[1:]); continue
        a, b = (part.split("-") + [part])[:2]
        a, b = int(a), int(b)
        if last is not None and a > last + 1:
            out.append("…")
        out.extend(lines[a - 1:b])
        last = b
    lines = out
body = "\n".join(lines)
text = open(f).read()
blocks = list(re.finditer(r"```agent\n(.*?)\n```", text, re.S))
m = blocks[n - 1]
text = text[:m.start()] + "```agent\n" + header + "\n" + body + "\n```" + text[m.end():]
open(f, "w").write(text)
print(f"{f}: block {n} replaced, {len(lines)} lines")
