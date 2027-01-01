"""Combine every auditor's numbers.csv into ALL-NUMBERS.csv and print the status counts.

Run from the repository root:
    python audit/numbers-check-2027-01-01/combine_tables.py
"""
from __future__ import annotations

import csv
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
COLUMNS = ["id", "doc", "line", "paper_text", "quantity", "paper_value",
           "recomputed_value", "status", "rawest_source", "method", "notes"]
STATUSES = ["match", "rounding", "mismatch", "overstatement", "summary-only",
            "untraceable", "not-checked"]


def main() -> int:
    rows = []
    per_folder: dict[str, Counter] = {}
    for sub in sorted(p for p in HERE.iterdir() if p.is_dir()):
        path = sub / "numbers.csv"
        if not path.exists():
            continue
        counts: Counter = Counter()
        with path.open(newline="", encoding="utf-8") as fh:
            for row in csv.DictReader(fh):
                status = (row.get("status") or "").strip().lower()
                counts[status] += 1
                out = {"section": sub.name}
                out.update({c: (row.get(c) or "").strip() for c in COLUMNS})
                out["status"] = status
                rows.append(out)
        per_folder[sub.name] = counts

    out_path = HERE / "ALL-NUMBERS.csv"
    with out_path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=["section"] + COLUMNS)
        writer.writeheader()
        writer.writerows(rows)

    total: Counter = Counter()
    width = max((len(k) for k in per_folder), default=8)
    print(f"{'section':<{width}}  " + "  ".join(f"{s:>12}" for s in STATUSES) + "  other   total")
    for name, counts in per_folder.items():
        total.update(counts)
        other = sum(v for k, v in counts.items() if k not in STATUSES)
        print(f"{name:<{width}}  " + "  ".join(f"{counts.get(s, 0):>12}" for s in STATUSES)
              + f"  {other:>5}  {sum(counts.values()):>6}")
    other = sum(v for k, v in total.items() if k not in STATUSES)
    print(f"{'ALL':<{width}}  " + "  ".join(f"{total.get(s, 0):>12}" for s in STATUSES)
          + f"  {other:>5}  {sum(total.values()):>6}")
    print(f"wrote {out_path.relative_to(HERE.parent.parent)} ({len(rows)} rows)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
