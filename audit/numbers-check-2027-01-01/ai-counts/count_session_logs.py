"""Independent count of the Claude Code session logs on Zenodo (ai-counts audit).

Paper: si.tex:1047-1052 "the logs of 496 sessions run by GitHub Actions in the repository from
29 July to December 2026 ... They hold 807 prompts ..., 7,337 replies, and 49,445 tool calls.
By starting model, the sessions are Claude Opus 5.5 (257), Fable 5 (147), Opus 5 (87), and
Fable 5.1 (5); 30 sessions used more than one model, 23 of them Fable 5 with Opus 4.8."
main.tex:403, 456: "The logs of 496 Claude Code sessions run by GitHub Actions in the
repository from 29 July to December 2026".

Input: the public Zenodo record 10.5281/zenodo.25776443 (powder-doser-ai-session-logs.zip,
md5 7b10965563f87aac0ad2a15c667224af), unpacked into a directory given as the first argument
(default /tmp/zen-ai-counts/x). The ZIP is not copied into the repo (43 MB; the record is
public and versioned). The session files are read as data only.

Counts come from the per-session JSONL events (kind = session/prompt/reply/tool_call/...),
not from index.csv; index.csv is then compared. Session start times come from the GitHub
Actions runs API, saved in raw/session_runs.json by this script when --fetch is given.

Run from the repo root:
  python audit/numbers-check-2027-01-01/ai-counts/count_session_logs.py [DIR] [--fetch]
"""
import csv
import json
import os
import subprocess
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
args = [a for a in sys.argv[1:] if not a.startswith("--")]
D = Path(args[0]) if args else Path("/tmp/zen-ai-counts/x")
S = D / "sessions"

files = sorted(os.listdir(S))
print("session files:", len(files))
kinds = Counter()
start_model = Counter()
multi = Counter()
per_file = {}
for fn in files:
    k = Counter()
    models = Counter()
    first = None
    with open(S / fn) as f:
        for line in f:
            e = json.loads(line)
            k[e.get("kind")] += 1
            if e.get("kind") == "session" and first is None:
                first = e.get("model")
            if e.get("model") and e.get("kind") != "session":
                models[e["model"]] += 1
    kinds.update(k)
    start_model[first] += 1
    per_file[fn] = dict(k=k, first=first, models=models)
print("events by kind:", dict(kinds))
print("starting model (first 'session' event):", dict(start_model))
print("sessions with >1 'session' event:", sum(1 for v in per_file.values() if v["k"]["session"] > 1))

# index.csv comparison
idx = list(csv.DictReader(open(D / "index.csv")))
print("index rows:", len(idx))
tot = Counter()
sm = Counter()
mu = Counter()
for r in idx:
    for c in ("prompts", "replies", "tool_calls"):
        tot[c] += int(r[c])
    sm[r["starting_model"]] += 1
    used = [m for m in r["models_used"].split(";") if m] if r["models_used"] else []
    if len(used) > 1:
        mu[tuple(sorted(used))] += 1
print("index totals:", dict(tot))
print("index starting models:", dict(sm))
print("index sessions with >1 model:", sum(mu.values()), dict(mu))
mism = [r["file"] for r in idx
        if int(r["prompts"]) != per_file[r["file"]]["k"]["prompt"]
        or int(r["replies"]) != per_file[r["file"]]["k"]["reply"]
        or int(r["tool_calls"]) != per_file[r["file"]]["k"]["tool_call"]]
print("index rows whose counts differ from the JSONL:", len(mism), mism[:5])
print("months:", dict(Counter(r["month"] for r in idx)))

# Dates of the first and last sessions, from the Actions runs API (saved for offline re-runs)
runs_path = HERE / "raw" / "session_runs.json"
if "--fetch" in sys.argv:
    ids = sorted(int(fn.split("-")[-1].split(".")[0]) for fn in files)
    want = ids[:6] + ids[-6:]
    out = {}
    for rid in want:
        r = subprocess.run(["gh", "api", f"repos/vertical-cloud-lab/powder-doser/actions/runs/{rid}",
                            "--jq", "{id, created_at, run_started_at, event, name}"],
                           capture_output=True, text=True)
        out[rid] = json.loads(r.stdout) if r.returncode == 0 else {"error": r.stderr[:200]}
    runs_path.write_text(json.dumps(out, indent=1))
if runs_path.exists():
    for rid, v in json.load(open(runs_path)).items():
        print("run", rid, v)
