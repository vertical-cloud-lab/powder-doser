"""Model tags in requests to the GitHub Copilot coding agent (ai-counts audit).

Paper: SI Table tbl:aitools (paper/figures/data/ai_tools_table.tex) "Model tags in 233 of 300
requests"; "Claude Opus 4.7 and Opus 4.8 (most tagged requests); Haiku 4.5, Sonnet 4.6, and
Fable 5 (a few)"; main.tex:145 "mostly with Claude Opus 4.7--4.8"; table_ai_tools.tex
"Claude Opus 4.7, then Opus 4.8; a few requests on Haiku 4.5, Sonnet 4.6, and Fable 5".

A request here is an item written by a person (issue/PR body, conversation comment, PR line
comment; and, separately, PR review bodies) that contains @copilot. A tag is @copilot+<model>.
Reads raw/*.json (fetch_github.py). Writes nothing.
Run from the repo root: python audit/numbers-check-2027-01-01/ai-counts/count_copilot_tags.py
"""
import json
import re
from collections import Counter
from pathlib import Path

R = Path(__file__).resolve().parent / "raw"
iss = json.load(open(R / "issues.json"))
com = json.load(open(R / "issue_comments.json"))
rc = json.load(open(R / "review_comments.json"))
rv = json.load(open(R / "reviews.json"))
MENTION = re.compile(r"@copilot\b", re.I)
TAG = re.compile(r"@copilot\+([A-Za-z0-9.\-_]+)", re.I)

items = [("body", x["created_at"], x["user"], x["body"]) for x in iss]
items += [("comment", x["created_at"], x["user"], x["body"]) for x in com]
items += [("line comment", x["created_at"], x["user"], x["body"]) for x in rc]
items += [("review body", x["submitted_at"] or "", x["user"], x["body"]) for x in rv]

for label, kinds in (("bodies + comments + line comments", {"body", "comment", "line comment"}),
                     ("... + review bodies", {"body", "comment", "line comment", "review body"})):
    n = tagged = 0
    models = Counter()
    first_last = {}
    for kind, t, u, b in items:
        if kind not in kinds or u["type"] != "User" or not b or not MENTION.search(b):
            continue
        n += 1
        tags = {m.lower().rstrip(".,") for m in TAG.findall(b)}
        if tags:
            tagged += 1
            for m in tags:
                models[m] += 1
                first_last.setdefault(m, [t, t])
                first_last[m][0] = min(first_last[m][0], t)
                first_last[m][1] = max(first_last[m][1], t)
    print(f"{label}: {n} requests, {tagged} tagged")
    print("  requests per tagged model:", dict(models.most_common()))
    for m, (a, b) in sorted(first_last.items(), key=lambda kv: kv[1][0]):
        print(f"  {m}: {a[:10]} .. {b[:10]}")
