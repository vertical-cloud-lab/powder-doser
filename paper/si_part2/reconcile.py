#!/usr/bin/env python3
"""Reconcile SI Part 2 with its sources: the GitHub API cache and the session-log ZIP.

Counts, from each source, the threads, posts and sessions, and compares them with what the
PDF prints (its report and its text). Prints a table and exits 1 on a difference that the
cutoff and the documented rules do not explain.

    python3 paper/si_part2/reconcile.py --cache /tmp/si_part2_cache --zip ZIPDIR \
        --report paper/si_part2_report.json --pdf paper/si_part2.pdf
"""
import argparse
import csv
import json
import re
import subprocess
import sys
from pathlib import Path

CUTOFF = "2026-12-29T00:00:00Z"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cache", type=Path, required=True)
    ap.add_argument("--zip", type=Path, required=True)
    ap.add_argument("--report", type=Path, required=True)
    ap.add_argument("--pdf", type=Path, required=True)
    a = ap.parse_args()
    j = lambda n: json.loads((a.cache / f"{n}.json").read_text(encoding="utf-8"))
    issues, comments, rcs, reviews, discs = (j("issues"), j("issue_comments"), j("review_comments"),
                                             j("reviews"), j("discussions"))
    rep = json.loads(a.report.read_text(encoding="utf-8"))
    text = subprocess.run(["pdftotext", "-enc", "UTF-8", str(a.pdf), "-"], capture_output=True,
                          text=True).stdout
    rows = []
    bad = []

    def row(what, api, pdf, note=""):
        rows.append((what, api, pdf, note))
        if api != pdf and not note:
            bad.append(what)

    thr = [i for i in issues if i["created_at"] < CUTOFF]
    late_thr = [i["number"] for i in issues if i["created_at"] >= CUTOFF]
    row("Issues and pull requests opened through 28 Dec", len(thr),
        rep["issues"] + rep["pull_requests"],
        f"all-time {len(issues)}; opened 29-30 Dec: #{', #'.join(map(str, late_thr))}")
    row("Discussions", len(discs), rep["discussions"])
    kept = {p["post"] for p in rep.get("late_posts_kept", [])}
    c_in = [c for c in comments if c["created_at"] < CUTOFF]
    c_late = [c for c in comments if c["created_at"] >= CUTOFF]
    row("Issue and PR comments", len(c_in) + len(kept), rep["posts_by_kind"].get("comment", 0),
        f"through 28 Dec {len(c_in)}, plus the {len(kept)} on 29 Dec that started and answered the "
        f"last archived session; {len(c_late) - len(kept)} later comments left out; all-time {len(comments)}")
    r_in = [c for c in rcs if c["created_at"] < CUTOFF]
    row("Review comments", len(r_in), rep["posts_by_kind"].get("review comment", 0))
    allrev = [r for v in reviews.values() for r in v if r.get("submitted_at") and r["submitted_at"] < CUTOFF]
    printed = [r for r in allrev if (r.get("body") or "").strip() or r.get("state") != "COMMENTED"]
    row("Reviews with text or a verdict", len(printed), rep["posts_by_kind"].get("review", 0),
        f"{len(allrev) - len(printed)} empty reviews that only group review comments are not printed "
        f"on their own (their comments are)")
    dc = sum(len(d["comments"]) for d in discs)
    dr = sum(len(c["replies"]["nodes"]) for d in discs for c in d["comments"])
    row("Discussion comments", dc, rep["posts_by_kind"].get("discussion comment", 0))
    row("Discussion replies", dr, rep["posts_by_kind"].get("discussion reply", 0))
    total = len(thr) + len(discs) + len(c_in) + len(kept) + len(r_in) + len(printed) + dc + dr
    row("All posts", total, rep["posts"])
    # the PDF text: one header per post ("PERSON · comment · 2026-07-29 20:01 UTC"), after the
    # title page and the reading guide (which shows sample headers)
    # drop the page footers (a header can still meet one) and join the lines
    nofoot = re.sub(r"SI Part 2: design discussion and AI sessions\s+page \d+ of \d+", " ", text)
    body = re.sub(r"\s+", " ", "\f".join(nofoot.split("\f")[2:]))
    kinds = "opening post|comment|review comment|review|discussion comment|discussion reply"
    heads_re = re.compile(r"\b(PERSON|AGENT)\b(?: [^·]{1,60})? · (?:%s)\b[^·]{0,240}· \d{4}-? ?\d{2}-? ?\d{2} "
                          r"\d{2}:\d{2} UTC" % kinds)  # pdftotext drops a hyphen at a line end
    found = heads_re.findall(body)
    row("Post headers in the PDF text", total, len(found))
    row("  of them by people", rep["posts_by_people"], found.count("PERSON"))
    row("  of them by agents and bots", rep["posts_by_agents"], found.count("AGENT"))
    heads = set(re.findall(r"#(\d+) · (?:Issue|Pull request|Discussion) · ", text))
    row("Thread headings in the PDF text", len(thr) + len(discs), len(heads))

    idx = list(csv.DictReader(open(a.zip / "index.csv", encoding="utf-8", newline="")))
    row("Sessions in the ZIP", len(idx), rep["sessions_placed"])
    labels = set(re.findall(r"Session (S\d+) · Claude Code", text))
    row("Session boxes in the PDF text", len(idx), len(labels))
    zr = sum(int(r["replies"]) for r in idx)
    lo = (rep.get("left_out_contributions") or {}).get("replies_whole", 0)
    notes = []
    if rep["replies_printed_once"]:
        notes.append(f"{rep['replies_printed_once']} repeat an earlier reply of the same session and are printed once")
    if lo:
        notes.append(f"{lo} are left out whole, each counted and marked [Left out: discussion of a person's "
                     f"contributions]")
    row("Replies", zr, rep["replies_printed"] + rep["replies_printed_once"] + lo, "; ".join(notes))
    zp = sum(int(r["prompts"]) for r in idx)
    sp = rep["session_prompts"]
    left = sum(v for k, v in sp.items() if k.startswith("left out:"))
    noted = sum(v for k, v in sp.items() if k.startswith("noted:"))
    other = sp.get("printed: other prompt", 0)
    row("Prompts in the ZIP (all harness or skill text)", zp, left + noted + other,
        f"{left} left out as boilerplate, {noted} replaced by one-line notes, {other} printed")
    zt = sum(int(r["tool_calls"]) for r in idx)
    flat = re.sub(r"\s+", " ", text)
    meta = re.findall(r"Run \d+ · ([\d,]+) tool calls? · ([\d,]+) repl(?:y|ies) ·", flat)
    row("Session boxes with a run line", len(idx), len(meta))
    row("Tool calls, summed over the session boxes (not printed)", zt,
        sum(int(a.replace(",", "")) for a, _ in meta))
    row("Replies, summed over the session boxes", zr, sum(int(b.replace(",", "")) for _, b in meta))
    w = max(len(r[0]) for r in rows)
    print(f"{'':{w}}  {'source':>8}  {'PDF':>8}")
    for what, api, pdf, note in rows:
        flag = "" if api == pdf else ("  (explained)" if note else "  MISMATCH")
        print(f"{what:{w}}  {api:>8}  {pdf:>8}{flag}" + (f"\n{'':{w}}  {note}" if note else ""))
    if bad:
        sys.exit(f"reconcile: unexplained differences: {bad}")


if __name__ == "__main__":
    main()
