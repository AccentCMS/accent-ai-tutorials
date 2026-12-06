"""Print the token use of each model request of a recording.

Usage: python3 usage.py recordings/agent-shell/NAME.traffic.jsonl ...
"""
import json, sys
for path in sys.argv[1:]:
    print("==", path.split("/")[-1])
    for l in open(path):
        r = json.loads(l)
        if "error" in r: print("  ERROR", r["error"]); continue
        req = r.get("request") or {}
        usage = None; reasoning = 0; content = 0
        for line in r["response"].split("\n"):
            if line.startswith("data: ") and "[DONE]" not in line:
                try: d = json.loads(line[6:])
                except Exception: continue
                if d.get("usage"): usage = d["usage"]
                for ch in d.get("choices") or []:
                    dl = ch.get("delta") or {}
                    reasoning += len(dl.get("reasoning") or dl.get("reasoning_content") or "")
                    content += len(dl.get("content") or "")
        if not usage and r["response"].startswith("{"):
            try: usage = json.loads(r["response"]).get("usage")
            except Exception: pass
        print(f"  t={r['t']:7} msgs={len(req.get('messages') or []):3} stream={req.get('stream')} first={r.get('first_delta_s')} total={r['total_s']} usage={usage and (usage.get('prompt_tokens'), usage.get('completion_tokens'))} reasoning_chars={reasoning} content_chars={content}")
