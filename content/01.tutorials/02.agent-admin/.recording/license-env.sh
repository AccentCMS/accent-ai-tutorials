# Source this file: it sets ACCENTCMS_LICENSE from a key file, so that the
# key is never typed on a command line or kept in shell history.
#
#   . content/01.tutorials/02.agent-admin/.recording/license-env.sh
#
# The file is ACCENT_LICENSE_FILE (default ~/.config/accent/core-plus.key).
# It may hold the bare key or a line ACCENTCMS_LICENSE="...". Keep it out
# of git.
ACCENTCMS_LICENSE="$(ACCENT_LICENSE_FILE="${ACCENT_LICENSE_FILE:-$HOME/.config/accent/core-plus.key}" python3 -I -c '
import os, re
s = open(os.environ["ACCENT_LICENSE_FILE"]).read().strip()
m = re.match(r"(?:export\s+)?ACCENTCMS_LICENSE\s*=\s*(.*)$", s)
v = m.group(1).strip() if m else s
if len(v) > 1 and v[0] in "\"\x27" and v[-1] == v[0]: v = v[1:-1]
print(v, end="")
')"
export ACCENTCMS_LICENSE
