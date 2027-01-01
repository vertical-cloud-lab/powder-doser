"""Independent count of commits by author class (ai-counts audit).

Paper: si.tex:1091 "the agents authored 789 of the 877 commits (90%)" between April and
September 2026; main.tex:403 "the agents authored 90% of all commits"; SI Fig. aiusage (b)
"Commits on all branches by author; commits that were later rebased onto another branch are
counted once."

Definition used here: every commit reachable from any ref (git log --all; the clone has all
origin/* branches), classified by author name: claude[bot] -> claude; copilot-swe-agent[bot]
or the one merge commit authored as "copilot" (github.com address) -> copilot; anyone else ->
people. Rebased/cherry-picked copies are collapsed on (author name, author timestamp, subject).
Window: author date 1 April to 30 September 2026, tested in UTC and in the author's own zone.

Run from the repo root: python audit/numbers-check-2027-01-01/ai-counts/count_commits.py
Writes nothing.
"""
import subprocess
from collections import Counter
from datetime import datetime, timezone

SEP = "\x1f"
out = subprocess.run(
    ["git", "log", "--all", f"--format=%H{SEP}%an{SEP}%at{SEP}%aI{SEP}%s{SEP}%P"],
    capture_output=True, text=True, check=True).stdout


def klass(name):
    if name == "claude[bot]":
        return "claude"
    if name in ("copilot-swe-agent[bot]", "copilot"):
        return "copilot"
    return "people"


rows = []
for line in out.splitlines():
    h, an, at, aI, s, parents = line.split(SEP)
    rows.append(dict(h=h, an=an, at=int(at), aI=aI, s=s, merge=len(parents.split()) > 1))

print("all commits on all refs:", len(rows))
uniq = {}
for r in rows:
    uniq.setdefault((r["an"], r["at"], r["s"]), r)
print("after collapsing (author, author time, subject):", len(uniq))


def window(rs, mode):
    res = Counter()
    for r in rs:
        if mode == "utc":
            d = datetime.fromtimestamp(r["at"], tz=timezone.utc).date().isoformat()
        else:  # author's local date
            d = r["aI"][:10]
        if "2026-04-01" <= d <= "2026-09-30":
            res[klass(r["an"])] += 1
    return res


for label, rs in (("raw", rows), ("deduped", list(uniq.values()))):
    for mode in ("utc", "local"):
        c = window(rs, mode)
        tot = sum(c.values())
        ai = c["claude"] + c["copilot"]
        print(f"{label:8s} {mode:5s} Apr-Sep: claude {c['claude']}, copilot {c['copilot']}, "
              f"people {c['people']}, total {tot}, agents {ai} ({100*ai/tot:.1f}%)")

# Whole history, for 'all commits' in main.tex:403 read literally
c = Counter(klass(r["an"]) for r in uniq.values())
tot = sum(c.values())
print("deduped, whole history:", dict(c), "total", tot,
      f"agents {(c['claude']+c['copilot'])/tot*100:.1f}%")

# Dedup alternatives: patch-id would merge identical diffs; here also report merges
c = Counter()
for r in uniq.values():
    d = datetime.fromtimestamp(r["at"], tz=timezone.utc).date().isoformat()
    if "2026-04-01" <= d <= "2026-09-30":
        c[(klass(r["an"]), r["merge"])] += 1
print("deduped UTC Apr-Sep by (class, is_merge):", dict(c))
