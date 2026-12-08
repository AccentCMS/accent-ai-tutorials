"""Record the sessions of tutorial 1, in order.

Usage: python3 record.py [NAME ...]

With no NAME, it records every session. It runs in the git checkout that
holds this file, resets the practice pages before each session, and
writes the raw recordings to recordings/agent-shell/ in the root of the
checkout (ignored by git). Set RECORD_OUT to write them elsewhere.

Set RECORD_MODEL to run the sessions with another model, as chapter 9
did: RECORD_MODEL=qwen4:35b-a3b. It adds --model to each session and
leaves out the sessions with gemma4.

The site config sets agent.llm.max_completion_tokens to 16384, so the
commands do not pass the flag, except where a chapter shows another value.
"""
import copy, json, os, subprocess, sys, time, urllib.request

S = os.path.dirname(os.path.abspath(__file__))
W = subprocess.run(["git", "-C", S, "rev-parse", "--show-toplevel"], capture_output=True, text=True,
                   check=True).stdout.strip()
R = os.environ.get("RECORD_OUT") or os.path.join(W, "recordings", "agent-shell")
ONLY = set(sys.argv[1:])

LIST = "List every page under /tutorials/agent-shell/playground. For each page, give the title, the word count, and one sentence about what it contains. Do not edit anything."
AUDIT = "Compare /tutorials/agent-shell/playground/pricing, /tutorials/agent-shell/playground/faq and /tutorials/agent-shell/playground/release-notes. List every fact on which two pages disagree."
LEADG = "Suggest a better lead for /tutorials/agent-shell/playground/release-notes: one sentence of at most 20 words that names the three main changes. Answer with the sentence only. Do not edit anything."
HEADS = "Make every heading of /tutorials/agent-shell/playground/release-notes use sentence case. Change nothing else."
GEMMA = ["--model", "gemma4:31b-it-q8_0"]

A = ["accent", "agent"]
SESSIONS = [
    dict(name="01a-limit-4096", default="deny", cold=True,
         cmd=A + [LIST, "--max-steps", "12", "--max-seconds", "300", "--max-completion-tokens", "4096"]),
    dict(name="01b-config-16384", default="deny",
         cmd=A + [LIST, "--max-steps", "12", "--max-seconds", "300"]),
    dict(name="02-audit", default="deny",
         cmd=A + [AUDIT + " For each one, quote the sentence from each page. Do not edit anything.",
                  "--max-steps", "10", "--max-seconds", "300"]),
    dict(name="03-spelling", replies=["approve"], default="deny",
         cmd=A + ["Fix the spelling mistakes in /tutorials/agent-shell/playground/release-notes. Change nothing else.",
                  "--max-steps", "10", "--max-seconds", "300"]),
    # The goal does not say which case. When the model asks, the operator
    # answers title case and approves. When it chooses, the operator reads
    # the diff and asks for the other case.
    dict(name="04a-steer", default="deny",
         replies=[{"asked": "approve",
                   "not_asked": {"if": r"^  \+## Known issues$",
                                 "then": "steer: Use title case for every heading, like Bug Fixes. Do not change the words.",
                                 "else": "steer: Use sentence case for every heading, like New features. Do not change the words."}},
                  "approve"],
         answers=["Title case, like Bug Fixes. Do not change the words."],
         cmd=A + ["Make the headings of /tutorials/agent-shell/playground/release-notes consistent. Change nothing else.",
                  "--max-steps", "10", "--max-seconds", "300"]),
    dict(name="04b-deny", default="deny",
         replies=["deny: Too much hype. Keep it factual and calm: at most two sentences, and keep the three things it names.", "approve"],
         cmd=A + ["Rewrite the first paragraph of /tutorials/agent-shell/playground/release-notes so that it is more exciting. Change nothing else.",
                  "--max-steps", "10", "--max-seconds", "300"]),
    dict(name="05a-steps3", default="approve",
         cmd=A + ["Fix every page under /tutorials/agent-shell/playground: the spelling, the heading case, and each fact that disagrees with /tutorials/agent-shell/playground/pricing.",
                  "--max-steps", "3", "--max-seconds", "300"]),
    dict(name="05b-kill", default="deny", kill=2, fresh_log="audit.jsonl",
         cmd=A + [AUDIT + " Do not edit anything.", "--session-log", "audit.jsonl", "--max-steps", "10"]),
    dict(name="05c-resume", default="deny",
         cmd=A + [AUDIT + " Do not edit anything.", "--session-log", "audit.jsonl", "--resume", "--max-steps", "10"]),
    dict(name="06a-lead-text", default="deny",
         cmd=A + [LEADG, "--max-steps", "4", "--max-seconds", "200"]),
    dict(name="06b-lead-write", replies=["approve"], default="deny",
         cmd=A + ["Write a better lead for /tutorials/agent-shell/playground/release-notes: one sentence of at most 20 words that names the three main changes. Change nothing else.",
                  "--max-steps", "6", "--max-seconds", "300"]),
    # The same goal: the operator reads the diff and denies a body change.
    dict(name="06c-lead-deny", default="deny",
         replies=["deny: Not the body. The lead is the field lead in the frontmatter of the page. Set it with update_frontmatter.", "approve"],
         cmd=A + ["Write a better lead for /tutorials/agent-shell/playground/release-notes: one sentence of at most 20 words that names the three main changes. Change nothing else.",
                  "--max-steps", "6", "--max-seconds", "300"]),
    # A goal that names the field.
    dict(name="06d-lead-field", replies=["approve"], default="deny",
         cmd=A + ["Set the frontmatter field lead of /tutorials/agent-shell/playground/release-notes to a better lead: one sentence of at most 20 words that names the three main changes. Change nothing else.",
                  "--max-steps", "6", "--max-seconds", "300"]),
    # Chapter 7, pattern 1: the answer from stdout into update-frontmatter.
    dict(name="07a-pipe", shell=True, no_endpoint=True, stdin_null=True,
         cmd=["bash", "-c",
              'LEAD=$(accent agent "$GOAL" --max-steps 4 --endpoint "$ACCENT_PROXY_ENDPOINT" 2>/dev/null </dev/null); '
              'case "$LEAD" in ""|"["*) echo "no lead: $LEAD" >&2; exit 1 ;; esac; '
              'accent content update-frontmatter /tutorials/agent-shell/playground/release-notes --set "lead=$LEAD" --format plain'],
         env={"GOAL": LEADG}),
    dict(name="07b-safe", stdin_null=True,
         cmd=A + ["Fix the spelling mistakes in /tutorials/agent-shell/playground/release-notes. Change nothing else.", "--max-steps", "6"]),
    dict(name="07c-approve-all", stdin_null=True,
         cmd=["python3", "tools/approve-all.py",
              "Make /tutorials/agent-shell/playground/faq agree with /tutorials/agent-shell/playground/pricing. Change only the facts that disagree.",
              "--max-steps", "8"]),
    dict(name="08-team-section", replies=["approve"], default="deny",
         cmd=A + ["Add one sentence to the first paragraph of /tutorials/agent-shell/playground/team: we answer in English, German and Portuguese. Change nothing else.",
                  "--max-steps", "8", "--max-seconds", "300"]),
    # Chapter 1, which model: the same two goals with both models, warm.
    dict(name="09a-inkling-headings", default="approve",
         cmd=A + [HEADS, "--max-steps", "8", "--max-seconds", "300"]),
    dict(name="09b-gemma-warmup", default="deny",
         cmd=A + ["Answer with the word pong. Do not call a tool.", "--max-steps", "2"] + GEMMA),
    dict(name="09c-gemma-list", default="deny",
         cmd=A + [LIST, "--max-steps", "12", "--max-seconds", "300"] + GEMMA),
    dict(name="09d-gemma-headings", default="approve",
         cmd=A + [HEADS, "--max-steps", "8", "--max-seconds", "300"] + GEMMA),
    # More inventory runs of both models, warm, for the range in chapter 1.
    dict(name="10a-inkling-warmup", default="deny",
         cmd=A + ["Answer with the word pong. Do not call a tool.", "--max-steps", "2"]),
    dict(name="10b-inkling-list-2", default="deny",
         cmd=A + [LIST, "--max-steps", "12", "--max-seconds", "300"]),
    dict(name="10c-inkling-list-3", default="deny",
         cmd=A + [LIST, "--max-steps", "12", "--max-seconds", "300"]),
    dict(name="10d-gemma-warmup", default="deny",
         cmd=A + ["Answer with the word pong. Do not call a tool.", "--max-steps", "2"] + GEMMA),
    dict(name="10e-gemma-list-2", default="deny",
         cmd=A + [LIST, "--max-steps", "12", "--max-seconds", "300"] + GEMMA),
    dict(name="10f-gemma-list-3", default="deny",
         cmd=A + [LIST, "--max-steps", "12", "--max-seconds", "300"] + GEMMA),
    # rc.3 features: the reasoning effort (f462), with both models.
    dict(name="12a-inkling-list-low", default="deny",
         cmd=A + [LIST, "--max-steps", "12", "--max-seconds", "300", "--reasoning-effort", "low"]),
    dict(name="12b-inkling-4096-low", default="deny",
         cmd=A + [LIST, "--max-steps", "12", "--max-seconds", "300", "--max-completion-tokens", "4096", "--reasoning-effort", "low"]),
    dict(name="12c-gemma-list-low", default="deny",
         cmd=A + [LIST, "--max-steps", "12", "--max-seconds", "300", "--reasoning-effort", "low"] + GEMMA),
]

# Run each effort session while its model is warm: 12a and 12b after 10c, 12c last.
_by = {x["name"]: x for x in SESSIONS}
_rest = [x for x in SESSIONS if x["name"] not in ("12a-inkling-list-low", "12b-inkling-4096-low")]
_i = [x["name"] for x in _rest].index("10d-gemma-warmup")
SESSIONS = _rest[:_i] + [_by["12a-inkling-list-low"], _by["12b-inkling-4096-low"]] + _rest[_i:]

PRICE = "Change the price of the Pro plan on /tutorials/agent-shell/playground/pricing. Change nothing else."
SESSIONS += [
    # f463: a goal that the model cannot do without an answer.
    dict(name="13a-question", replies=["approve"], default="deny", answers=["$7 per month"],
         cmd=A + [PRICE, "--max-steps", "6", "--max-seconds", "300"]),
    dict(name="13b-question-closed", stdin_null=True,
         cmd=A + [PRICE, "--max-steps", "6", "--max-seconds", "300"]),
    dict(name="13c-approve-all-question", stdin_null=True,
         cmd=["python3", "tools/approve-all.py", PRICE, "--max-steps", "6", "--max-seconds", "90"]),
    dict(name="13d-approve-all-noask", stdin_null=True,
         cmd=["python3", "tools/approve-all.py", PRICE, "--max-steps", "6", "--max-seconds", "300", "--no-ask"]),
    # f473: a forced no-answer, and the chapter 7 pipe at a no-answer.
    dict(name="13e-limit-1024", default="deny",
         cmd=A + [LIST, "--max-steps", "12", "--max-seconds", "300", "--max-completion-tokens", "1024"]),
    dict(name="13f-pipe-no-answer", shell=True, no_endpoint=True, stdin_null=True,
         cmd=["bash", "-c",
              'LEAD=$(accent agent "$GOAL" --max-steps 4 --max-completion-tokens 64 --endpoint "$ACCENT_PROXY_ENDPOINT" 2>/dev/null </dev/null); '
              'echo "exit code of accent agent: $?" >&2; '
              'case "$LEAD" in ""|"["*) echo "no lead: $LEAD" >&2; exit 1 ;; esac; '
              'accent content update-frontmatter /tutorials/agent-shell/playground/release-notes --set "lead=$LEAD" --format plain'],
         env={"GOAL": LEADG}),
    # Chapter 1: the default limit, three more warm runs.
    dict(name="13g-4096-run2", default="deny",
         cmd=A + [LIST, "--max-steps", "12", "--max-seconds", "300", "--max-completion-tokens", "4096"]),
    dict(name="13h-4096-run3", default="deny",
         cmd=A + [LIST, "--max-steps", "12", "--max-seconds", "300", "--max-completion-tokens", "4096"]),
    dict(name="13i-4096-run4", default="deny",
         cmd=A + [LIST, "--max-steps", "12", "--max-seconds", "300", "--max-completion-tokens", "4096"]),
    # f462: thinking off.
    dict(name="13j-inkling-list-none", default="deny",
         cmd=A + [LIST, "--max-steps", "12", "--max-seconds", "300", "--reasoning-effort", "none"]),
    dict(name="13k-gemma-warmup", default="deny",
         cmd=A + ["Answer with the word pong. Do not call a tool.", "--max-steps", "2"] + GEMMA),
    dict(name="13l-gemma-list-none", default="deny",
         cmd=A + [LIST, "--max-steps", "12", "--max-seconds", "300", "--reasoning-effort", "none"] + GEMMA),
]

# Without ask_user, the request is the request of rc.2: does the tool change the thinking?
SESSIONS += [dict(name=f"14{c}-noask-list", default="deny",
                  cmd=A + [LIST, "--max-steps", "12", "--max-seconds", "300", "--no-ask"]) for c in "abc"]

# Chapter 7, pattern 1 for rc.3: the exit code decides.
PIPE_IF = ('if LEAD=$(accent agent "$GOAL" --max-steps 4 {extra}--endpoint "$ACCENT_PROXY_ENDPOINT" 2>/dev/null </dev/null); then '
           'accent content update-frontmatter /tutorials/agent-shell/playground/release-notes --set "lead=$LEAD" --format plain; '
           'else echo "no lead (exit code $?)" >&2; fi')
SESSIONS += [
    dict(name="15a-pipe-if", shell=True, no_endpoint=True, stdin_null=True,
         cmd=["bash", "-c", PIPE_IF.format(extra="")], env={"GOAL": LEADG}),
    dict(name="15b-pipe-if-limit", shell=True, no_endpoint=True, stdin_null=True,
         cmd=["bash", "-c", PIPE_IF.format(extra="--max-completion-tokens 64 ")], env={"GOAL": LEADG}),
]

# Chapter 9: more takes of two goals, and two tries to keep the blank line
# after the frontmatter. These sessions run only when you name them.
SPELL = "Fix the spelling mistakes in /tutorials/agent-shell/playground/release-notes."
KEEP = {"if": r"^  -$", "then": "deny: Keep the blank line after the frontmatter. Change only the misspelled words.",
        "else": "approve"}
_by = {x["name"]: x for x in SESSIONS}
BY_NAME = ([dict(copy.deepcopy(_by["04a-steer"]), name=f"04a-take{i}") for i in range(2, 6)]
           + [dict(copy.deepcopy(_by["13a-question"]), name=f"13a-take{i}") for i in range(2, 5)]
           + [dict(name="16a-blank-line-deny", default="deny", replies=[KEEP, KEEP],
                   cmd=A + [SPELL + " Change nothing else.", "--max-steps", "10", "--max-seconds", "300"]),
              dict(name="16b-blank-line-goal", replies=["approve"], default="deny",
                   cmd=A + [SPELL + " Keep the blank line after the frontmatter. Change nothing else.",
                            "--max-steps", "10", "--max-seconds", "300"])])
SESSIONS += [x for x in BY_NAME if x["name"] in ONLY]

MODEL = os.environ.get("RECORD_MODEL")
if MODEL:
    SESSIONS = [x for x in SESSIONS if GEMMA[1] not in x["cmd"]]
    for x in SESSIONS:
        c = x["cmd"] = list(x["cmd"])
        if c[:2] == A or c[:2] == ["python3", "tools/approve-all.py"]:
            c += ["--model", MODEL]
        else:
            c[2] = c[2].replace('accent agent "$GOAL"', 'accent agent "$GOAL" --model ' + MODEL)


def git(*args):
    return subprocess.run(["git", "-C", W, *args], capture_output=True, text=True).stdout


def unload(model="inkling-2-mini"):
    req = urllib.request.Request("http://127.0.0.1:11434/api/generate", method="POST",
                                 data=json.dumps({"model": model, "keep_alive": 0}).encode(),
                                 headers={"Content-Type": "application/json"})
    urllib.request.urlopen(req, timeout=60).read()
    time.sleep(3)


os.makedirs(R, exist_ok=True)
os.makedirs(os.path.join(W, "logs"), exist_ok=True)
summary = []
for s in SESSIONS:
    if ONLY and s["name"] not in ONLY:
        continue
    git("restore", "content/01.tutorials/01.agent-shell/playground")
    if s.get("cold"):
        unload(MODEL or "inkling-2-mini")
    if s.get("fresh_log"):
        p = os.path.join(W, s["fresh_log"])
        if os.path.exists(p):
            os.remove(p)
    cmd = list(s["cmd"])
    if cmd[:2] == A and "--session-log" not in cmd:
        cmd += ["--session-log", f"logs/rec-{s['name']}.jsonl"]
    args = [sys.executable, "-I", os.path.join(S, "run_session.py"), "--name", s["name"], "--cwd", W,
            "--out", R, "--replies", json.dumps(s.get("replies", [])), "--default", s.get("default", "approve"),
            "--timeout", "1000", "--answers", json.dumps(s.get("answers", []))]
    if s.get("kill"):
        args += ["--kill-after-tools", str(s["kill"])]
    if s.get("stdin_null"):
        args += ["--stdin-null"]
    if s.get("no_endpoint"):
        args += ["--no-endpoint"]
    env = dict(os.environ, **s.get("env", {}))
    print(f"== {s['name']}", flush=True)
    r = subprocess.run(args + ["--"] + cmd, capture_output=True, text=True, env=env)
    line = r.stdout.strip().splitlines()[-1] if r.stdout.strip() else r.stderr[-500:]
    print(line, flush=True)
    diff = git("diff", "content/01.tutorials/01.agent-shell/playground")
    open(os.path.join(R, s["name"] + ".diff"), "w").write(diff)
    summary.append({"name": s["name"], "result": line, "diff_lines": diff.count("\n")})
    json.dump(summary, open(os.path.join(R, "summary-" + ("-".join(sorted(ONLY)) if ONLY else "all")[:60] + ".json"), "w"), indent=1)
git("restore", "content/01.tutorials/01.agent-shell/playground")
if not MODEL:
    unload("gemma4:31b-it-q8_0")
print("ALL DONE", flush=True)
