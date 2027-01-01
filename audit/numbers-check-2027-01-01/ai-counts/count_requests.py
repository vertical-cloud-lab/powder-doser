"""Independent count of requests to the coding agents (ai-counts audit).

Paper: main.tex:403 and si.tex:1089 "team members addressed the two coding agents 754 times
between April and September 2026"; SI Fig. aiusage (a) defines a request as "comments and
issue or pull-request descriptions written by a team member that address @copilot or @claude,
plus pull requests the Copilot coding agent opened when assigned an issue."

Reads the saved API records in raw/ (fetch_github.py). Counts several readings of the
definition so the effect of each choice is visible. Writes nothing.

Run from the repo root: python audit/numbers-check-2027-01-01/ai-counts/count_requests.py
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
ds = json.load(open(R / "discussions.json"))

CLAUDE = re.compile(r"(?<![\w/.-])@claude\b(?!-print)", re.I)
CLAUDE_ANY = re.compile(r"(?<![\w/.-])@claude\b", re.I)
COPILOT = re.compile(r"(?<![\w/.-])@copilot\b", re.I)
AUTHORS = {"sgbaird", "sgbaird-alt", "sgbaird-yolo", "swcharles", "williamulbz", "lbwinters"}


def strip_quotes(body):
    # drop quoted reply lines ("> ...") and fenced code
    body = re.sub(r"```.*?```", "", body, flags=re.S)
    return "\n".join(l for l in body.splitlines() if not l.lstrip().startswith(">"))


def items():
    for x in iss:
        yield ("body_pr" if x["is_pr"] else "body_issue", x["user"], x["created_at"], x["body"], x["number"])
    for x in com:
        yield ("comment", x["user"], x["created_at"], x["body"], x["issue_number"])
    for x in rc:
        yield ("review_comment", x["user"], x["created_at"], x["body"], x["pr_number"])
    for x in rv:
        yield ("review_body", x["user"], x["submitted_at"] or "", x["body"], x["pr_number"])
    for d in ds:
        yield ("disc_body", d["user"], d["created_at"], d["body"], d["number"])
        for c in d["comments"]:
            yield ("disc_comment", c["user"], c["created_at"], c["body"], d["number"])
            for r in c["replies"]:
                yield ("disc_comment", r["user"], r["created_at"], r["body"], d["number"])


def count(humans, kinds, lo="2026-04-01", hi="2026-10-01", quotes=True, claude_re=CLAUDE):
    c = Counter()
    for kind, u, t, body, num in items():
        if kind not in kinds or not body or not (lo <= t < hi):
            continue
        if u["type"] != "User" or (humans is not None and u["login"] not in humans):
            continue
        b = body if quotes else strip_quotes(body)
        cl, cp = bool(claude_re.search(b)), bool(COPILOT.search(b))
        if cl and cp:
            c["both"] += 1
        elif cl:
            c["claude"] += 1
        elif cp:
            c["copilot"] += 1
    # Copilot-authored pull requests
    c["copilot_prs"] = sum(1 for x in iss if x["is_pr"] and x["user"]["login"] == "Copilot"
                           and lo <= x["created_at"] < hi)
    c["total"] = c["claude"] + c["copilot"] + c["both"] + c["copilot_prs"]
    return dict(c)


BASE = {"body_issue", "body_pr", "comment"}
WITH_REVIEW = BASE | {"review_comment", "review_body"}
ALL = WITH_REVIEW | {"disc_body", "disc_comment"}
print("window: created_at (UTC) 2026-04-01 .. 2026-09-30")
for label, humans in (("any person", None), ("four authors' accounts", AUTHORS)):
    for kl, kinds in (("issue/PR bodies + conversation comments", BASE),
                      ("+ PR line comments and review bodies", WITH_REVIEW),
                      ("+ discussions", ALL)):
        print(f"{label:24s} | {kl:42s} |", count(humans, kinds))
print("any person, with review comments, quoted lines and code blocks removed:",
      count(None, WITH_REVIEW, quotes=False))
print("any person, with review comments, @claude-print also counted:",
      count(None, WITH_REVIEW, claude_re=CLAUDE_ANY))

# Who wrote the requests (any person, with review comments)
who = Counter()
for kind, u, t, body, num in items():
    if kind in WITH_REVIEW and body and "2026-04-01" <= t < "2026-10-01" and u["type"] == "User":
        if CLAUDE.search(body) or COPILOT.search(body):
            who[u["login"]] += 1
print("requests by login:", dict(who.most_common()))
# Copilot PRs by month
m = Counter(x["created_at"][:7] for x in iss if x["is_pr"] and x["user"]["login"] == "Copilot")
print("Copilot-authored PRs by month:", dict(sorted(m.items())))


# --- Re-implementation of the build script's definition (read after the counts above) ---
# build_ai_usage.py: any non-bot author; issue/PR bodies, conversation comments and PR line
# comments (no review bodies, no discussions); one request per agent named in an item
# (regex @(copilot|claude)\b, which also matches @claude-print); plus every Copilot-authored PR.
# No date window in the script: the CSV was written at 2026-10-01T04:18Z (commit 96bf760).
SCRIPT_RE = re.compile(r"@(copilot|claude)\b", re.I)


def script_count(hi):
    c = Counter()
    for kind, u, t, body, num in items():
        if kind not in {"body_issue", "body_pr", "comment", "review_comment"}:
            continue
        if not (t < hi):
            continue
        if u["type"] != "User" or (u["login"] or "").endswith("[bot]"):
            continue
        for a in {m.lower() for m in SCRIPT_RE.findall(body or "")}:
            c[a] += 1
    c["copilot"] += sum(1 for x in iss if x["is_pr"] and x["user"]["login"] == "Copilot"
                        and x["created_at"] < hi)
    return dict(c), sum(c.values())


for hi, label in (("2026-10-01T00:00:00Z", "to end of 30 Sep UTC"),
                  ("2026-10-01T04:18:01Z", "to CSV build time, 1 Oct 04:18 UTC"),
                  ("2026-10-01T06:00:00Z", "to end of 30 Sep in Utah (MDT)")):
    print("script definition,", label, script_count(hi))
