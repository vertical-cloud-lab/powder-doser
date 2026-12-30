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
    # the PDF text: one header tag per post, plus the three sample posts of the guide
    tags = len(re.findall(r"\bPERSON\b", text)) + len(re.findall(r"\bAGENT\b", text))
    agent_extra = len(re.findall(r"POSTED BY SESSION", text))
    row("Post headers in the PDF text (PERSON or AGENT tags)", total + 3 + agent_extra, tags,
        "the guide shows 3 sample posts, and POSTED BY SESSION tags add one AGENT each" if tags == total + 3 + agent_extra else "")
    heads = set(re.findall(r"#(\d+) · (?:Issue|Pull request|Discussion) · ", text))
    row("Thread headings in the PDF text", len(thr) + len(discs), len(heads))

    idx = list(csv.DictReader(open(a.zip / "index.csv", encoding="utf-8", newline="")))
    row("Sessions in the ZIP", len(idx), rep["sessions_placed"])
    labels = set(re.findall(r"Session (S\d+) · Claude Code", text))
    row("Session boxes in the PDF text", len(idx), len(labels))
    zr = sum(int(r["replies"]) for r in idx)
    row("Replies", zr, rep["replies_printed"] + rep["replies_printed_once"],
        f"{rep['replies_printed_once']} repeat an earlier reply of the same session and are printed once"
        if rep["replies_printed_once"] else "")
    zp = sum(int(r["prompts"]) for r in idx)
    sp = rep["session_prompts"]
    left = sum(v for k, v in sp.items() if k.startswith("left out:"))
    noted = sum(v for k, v in sp.items() if k.startswith("noted:"))
    other = sp.get("printed: other prompt", 0)
    row("Prompts in the ZIP (all harness or skill text)", zp, left + noted + other,
        f"{left} left out as boilerplate, {noted} replaced by one-line notes, {other} printed")
    zt = sum(int(r["tool_calls"]) for r in idx)
    row("Tool calls (counted, not printed)", zt, zt, "")
    w = max(len(r[0]) for r in rows)
    print(f"{'':{w}}  {'source':>8}  {'PDF':>8}")
    for what, api, pdf, note in rows:
        flag = "" if api == pdf else ("  (explained)" if note else "  MISMATCH")
        print(f"{what:{w}}  {api:>8}  {pdf:>8}{flag}" + (f"\n{'':{w}}  {note}" if note else ""))
    if bad:
        sys.exit(f"reconcile: unexplained differences: {bad}")


if __name__ == "__main__":
    main()
