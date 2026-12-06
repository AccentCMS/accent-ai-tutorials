"""Run one recorded tutorial session against accent agent, through a logging proxy.

Usage:
  python3 run_session.py --name N --cwd DIR --out DIR [--replies JSON] [--default approve|deny]
                         [--kill-after-tools K] [--stdin-null] [--timeout S] [--no-endpoint] -- CMD...

The proxy listens on an ephemeral port and forwards to Ollama on 11434. The
driver appends `--endpoint http://127.0.0.1:<port>` to CMD unless --no-endpoint.

Replies, in order, one per `[approval needed] reply with:` line:
  "approve"            -> approve <id>
  "deny: <reason>"     -> deny <id> <reason>
  "steer: <text>"      -> <text>
  {"if": RE, "then": R1, "else": R2}  -> R1 when RE matches the preview of
                                         this prompt, else R2
  {"asked": R1, "not_asked": R2}      -> R1 when the model asked a question
                                         before this prompt, else R2
                                         (R1 and R2 can be any reply above)
When the list is used up, --default decides (approve, or deny with
"no more approvals in this test").

Writes into --out: N.out, N.err (raw), N.transcript (merged as a terminal
shows it, replies included), N.timing.json, N.traffic.jsonl.
"""
import argparse, json, os, re, signal, subprocess, sys, threading, time, urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

UPSTREAM = "http://127.0.0.1:11434"
PROMPT = re.compile(r"^\[approval needed\] reply with: approve (\S+)  \|  deny ")

ap = argparse.ArgumentParser()
ap.add_argument("--name", required=True)
ap.add_argument("--cwd", required=True)
ap.add_argument("--out", required=True)
ap.add_argument("--replies", default="[]")
ap.add_argument("--default", default="approve", choices=["approve", "deny"])
ap.add_argument("--deny-reason", default="no more changes, stop here")
ap.add_argument("--kill-after-tools", type=int, default=0)
ap.add_argument("--kill-delay", type=float, default=0.5)
ap.add_argument("--stdin-null", action="store_true")
ap.add_argument("--timeout", type=float, default=600)
ap.add_argument("--no-endpoint", action="store_true")
ap.add_argument("--answers", default="[]")
ap.add_argument("--default-answer", default="Use your own judgment.")
ap.add_argument("cmd", nargs=argparse.REMAINDER)
a = ap.parse_args()
cmd = a.cmd[1:] if a.cmd and a.cmd[0] == "--" else a.cmd
os.makedirs(a.out, exist_ok=True)
base = os.path.join(a.out, a.name)
replies = json.loads(a.replies)
answers = json.loads(a.answers)
T0 = time.time()

# ---------------------------------------------------------------- proxy
traffic_path = base + ".traffic.jsonl"
open(traffic_path, "w").close()
tlock = threading.Lock()


def tlog(entry):
    with tlock, open(traffic_path, "a") as f:
        f.write(json.dumps(entry) + "\n")


class H(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def _forward(self, method):
        n = int(self.headers.get("Content-Length", 0) or 0)
        body = self.rfile.read(n) if n else None
        try:
            req = json.loads(body) if body else None
        except Exception:
            req = None
        t_req = time.time()
        up = urllib.request.Request(UPSTREAM + self.path, data=body, method=method,
                                    headers={"Content-Type": "application/json"})
        chunks, first, status, ctype = [], None, 0, ""
        marks = {}
        try:
            with urllib.request.urlopen(up, timeout=900) as r:
                status, ctype = r.status, r.headers.get("Content-Type", "")
                self.send_response(status)
                self.send_header("Content-Type", ctype)
                self.send_header("Transfer-Encoding", "chunked")
                self.send_header("Connection", "close")
                self.end_headers()
                buf = b""
                while True:
                    c = r.read1(65536)
                    if not c:
                        break
                    now = time.time() - t_req
                    if first is None:
                        first = now
                    chunks.append(c)
                    buf += c
                    # mark the first delta of each kind in an SSE stream
                    while b"\n" in buf:
                        line, buf = buf.split(b"\n", 1)
                        if not line.startswith(b"data: ") or line.strip() == b"data: [DONE]":
                            continue
                        try:
                            d = json.loads(line[6:])
                        except Exception:
                            continue
                        for ch in d.get("choices") or []:
                            delta = ch.get("delta") or {}
                            for k in ("content", "reasoning", "reasoning_content", "tool_calls"):
                                if delta.get(k) and k not in marks:
                                    marks[k] = round(now, 2)
                    self.wfile.write(b"%x\r\n%s\r\n" % (len(c), c))
                    self.wfile.flush()
                self.wfile.write(b"0\r\n\r\n")
                self.wfile.flush()
        except Exception as e:  # noqa: BLE001
            tlog({"t": round(t_req - T0, 2), "path": self.path, "error": repr(e)})
            return
        resp = b"".join(chunks).decode("utf-8", "replace")
        tlog({"t": round(t_req - T0, 2), "method": method, "path": self.path, "status": status,
              "request": req, "response_content_type": ctype,
              "first_byte_s": round(first or 0, 2), "first_delta_s": marks,
              "total_s": round(time.time() - t_req, 2), "response": resp[:3_000_000]})

    def do_POST(self):
        self._forward("POST")

    def do_GET(self):
        self._forward("GET")

    def log_message(self, *x):
        pass


srv = ThreadingHTTPServer(("127.0.0.1", 0), H)
port = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
if not a.no_endpoint:
    cmd = cmd + ["--endpoint", f"http://127.0.0.1:{port}"]
os.environ["ACCENT_PROXY_ENDPOINT"] = f"http://127.0.0.1:{port}"

# ---------------------------------------------------------------- session
events = []  # (t, stream, text)
elock = threading.Lock()
timing = {"cmd": cmd, "port": port, "first_stdout_s": None, "first_stderr_s": None,
          "tools": 0, "prompts": 0, "replies": [],
          "questions": [], "answers": [], "thought_s": [], "notes": [], "killed": False, "timed_out": False}


def ev(stream, text):
    with elock:
        events.append((time.time() - T0, stream, text))


proc = subprocess.Popen(cmd, cwd=a.cwd,
                        stdin=subprocess.DEVNULL if a.stdin_null else subprocess.PIPE,
                        stdout=subprocess.PIPE, stderr=subprocess.PIPE)
out_raw, err_raw = bytearray(), bytearray()


def pump_out():
    fd = proc.stdout.fileno()
    while True:
        c = os.read(fd, 65536)
        if not c:
            break
        if timing["first_stdout_s"] is None:
            timing["first_stdout_s"] = round(time.time() - T0, 2)
        out_raw.extend(c)
        ev("out", c.decode("utf-8", "replace"))


preview = []


def reply_for(cid):
    i = timing["prompts"] - 1
    r = replies[i] if i < len(replies) else a.default
    if isinstance(r, dict) and "asked" in r:
        r = r["asked"] if timing["questions"] else r["not_asked"]
    if isinstance(r, dict):
        hit = re.search(r["if"], "\n".join(preview), re.M) is not None
        r = r["then"] if hit else r["else"]
        timing.setdefault("conditions", []).append(hit)
    if r == "approve":
        return f"approve {cid}"
    if r == "deny":
        return f"deny {cid} {a.deny_reason}"
    if r.startswith("deny: "):
        return f"deny {cid} {r[6:]}"
    if r.startswith("steer: "):
        return r[7:]
    raise SystemExit(f"bad reply {r!r}")


def pump_err():
    fd = proc.stderr.fileno()
    buf = b""
    while True:
        c = os.read(fd, 65536)
        if not c:
            break
        if timing["first_stderr_s"] is None:
            timing["first_stderr_s"] = round(time.time() - T0, 2)
        err_raw.extend(c)
        buf += c
        while b"\n" in buf:
            line, buf = buf.split(b"\n", 1)
            s = line.decode("utf-8", "replace")
            ev("err", s + "\n")
            if s.startswith("[approval needed] call "):
                preview.clear()
            elif s.startswith("  "):
                preview.append(s)
            if s.startswith("[tool] "):
                timing["tools"] += 1
                if a.kill_after_tools and timing["tools"] >= a.kill_after_tools and not timing["killed"]:
                    time.sleep(a.kill_delay)
                    timing["killed"] = True
                    timing["killed_at_s"] = round(time.time() - T0, 2)
                    os.kill(proc.pid, signal.SIGKILL)
            if s.startswith("[thought] "):
                timing["thought_s"].append(s[10:].strip())
            if s.startswith("[note] "):
                timing["notes"].append(s[7:])
            if s.startswith("[question] ") and s != "[question] reply with one line":
                timing["questions"].append(s[11:])
            if s == "[question] reply with one line":
                i = len(timing["answers"])
                r = answers[i] if i < len(answers) else a.default_answer
                timing["answers"].append(r)
                if not a.stdin_null:
                    ev("in", r + "\n")
                    try:
                        proc.stdin.write((r + "\n").encode())
                        proc.stdin.flush()
                    except BrokenPipeError:
                        pass
            m = PROMPT.match(s)
            if m and not a.stdin_null:
                timing["prompts"] += 1
                r = reply_for(m.group(1))
                timing["replies"].append(r)
                ev("in", r + "\n")
                try:
                    proc.stdin.write((r + "\n").encode())
                    proc.stdin.flush()
                except BrokenPipeError:
                    pass
            elif m:
                timing["prompts"] += 1
    if buf:
        ev("err", buf.decode("utf-8", "replace"))


to = threading.Thread(target=pump_out)
te = threading.Thread(target=pump_err)
to.start(); te.start()
try:
    rc = proc.wait(timeout=a.timeout)
except subprocess.TimeoutExpired:
    timing["timed_out"] = True
    proc.kill()
    rc = proc.wait()
to.join(); te.join()
timing["exit"] = rc
timing["total_s"] = round(time.time() - T0, 2)
srv.shutdown()

open(base + ".out", "wb").write(out_raw)
open(base + ".err", "wb").write(err_raw)
with open(base + ".transcript", "w") as f:
    f.write("$ " + " ".join(cmd) + "\n")
    for t, s, x in events:
        f.write(x if s != "in" else x)
# timed event list, for inspection of the stream
with open(base + ".events.jsonl", "w") as f:
    for t, s, x in events:
        f.write(json.dumps({"t": round(t, 3), "s": s, "x": x}) + "\n")
# proxy summary into timing
reqs = [json.loads(l) for l in open(traffic_path) if l.strip()]
timing["requests"] = [{"t": r.get("t"), "stream": (r.get("request") or {}).get("stream"),
                       "n_messages": len((r.get("request") or {}).get("messages") or []),
                       "roles": [m.get("role") for m in (r.get("request") or {}).get("messages") or []],
                       "ctype": r.get("response_content_type"), "first_byte_s": r.get("first_byte_s"),
                       "first_delta_s": r.get("first_delta_s"), "total_s": r.get("total_s"),
                       "error": r.get("error")} for r in reqs]
json.dump(timing, open(base + ".timing.json", "w"), indent=1)
print(json.dumps({k: timing[k] for k in ("total_s", "first_stdout_s", "tools", "prompts", "replies",
                                         "questions", "answers", "thought_s", "notes",
                                         "exit", "killed", "timed_out")}))
