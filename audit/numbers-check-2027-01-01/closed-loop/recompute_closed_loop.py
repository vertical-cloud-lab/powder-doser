#!/usr/bin/env python
"""Independent recomputation of the closed-loop (protocols G and H) numbers.

Run from the repository root:
    python audit/numbers-check-2027-01-01/closed-loop/recompute_closed_loop.py

Reads only committed raw records:
  * data/battery/<run>/raw_serial_<powder>.log   (firmware serial stream; DOSE lines
    and the per-poll / per-cycle controller lines)
  * data/battery/<run>/doses_<powder>.csv        (written live by the capture script,
    used only for the two brown-rice-flour runs that have no raw log)
  * data/battery/<run>/run_<powder>.json         (qc verdict of each run, and the
    amendment note that reconstructs calcium lactate's sixth round-2 dose)
It does NOT read any file under paper/.  It writes only into this audit folder.
"""
import csv
import glob
import json
import os
import re
import statistics as st
from collections import defaultdict

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
OUT = os.path.dirname(os.path.abspath(__file__))
BAT = os.path.join(ROOT, "data", "battery")

# powder order and class (mg/rev at 22.5 deg from Table 1 is only used to name classes)
FREE = ["alsi10mg", "silicon-110-200", "sodium-sulfate", "calcium-lactate",
        "barium-chloride", "xanthan-gum", "salt"]          # >= 146 mg/rev
SLOW = ["carboxymethyl-cellulose", "white-rice-flour", "sodium-alginate"]  # 10-26 mg/rev
NONE = ["brown-rice-flour", "silicon-325", "fumed-silica"]
RESEARCH = ["alsi10mg", "silicon-110-200", "sodium-sulfate", "barium-chloride",
            "silicon-325", "fumed-silica"]

num = r"([-+]?\d+\.\d+|[-+]?\d+)"
RE_START = re.compile(r"^\[dose\] three-phase dose to (\d+\.\d+) g")
RE_PH_START = re.compile(r"^=== phase (\d)/3 '(\w+)' start: " + num + r" g to go, exit at " + num)
RE_PH_SKIP = re.compile(r"^=== phase (\d)/3 '(\w+)' skipped \(" + num + r" g to go")
RE_PH_END = re.compile(r"^=== phase (\d)/3 '(\w+)' end \((\d+) cycles\): mass " + num +
                       r" / " + num + r" g \(" + num + r" g to go, " + num +
                       r" g this phase\), elapsed " + num + r" s")
RE_CYC = re.compile(r"^\[phase (\d) (\w+)\] cycle (\d+): mass " + num + r" / " + num +
                    r" g \(" + num + r" g to go, " + num + r" g this cycle\), elapsed " + num)
RE_POLL = re.compile(r"^\[phase 1 bulk\] poll (\d+)[^:]*: mass " + num + r" / " + num +
                     r" g \(" + num + r" g to go, " + num + r" g this poll\), elapsed " + num)
RE_SETTLED = re.compile(r"^\[phase 1 bulk\] settled: mass " + num + r" / " + num +
                        r" g \(" + num + r" g to go, " + num + r" g while settling\), elapsed " + num)
DOSE_FIELDS = ["n", "target_g", "dispensed_g", "error_g", "status", "elapsed_s",
               "auger_rev", "taps", "phase_cycles", "t_ms"]


def parse_log(path):
    doses, cur = [], None
    for line in open(path, errors="replace"):
        line = line.rstrip("\n")
        m = RE_START.match(line)
        if m:
            cur = {"phases": {}, "fine_cycles": [], "tap_cycles": [], "bulk_polls": [],
                   "settled": None, "ph_end_t": {}, "bulk_started": False,
                   "bulk_start_togo": None, "order": []}
            continue
        if cur is None:
            continue
        m = RE_PH_START.match(line)
        if m:
            ph = m.group(2)
            cur["order"].append(ph)
            if ph == "bulk":
                cur["bulk_started"] = True
                cur["bulk_start_togo"] = float(m.group(3))
            continue
        m = RE_PH_END.match(line)
        if m:
            ph = m.group(2)
            cur["phases"][ph] = {"cycles": int(m.group(3)), "mass": float(m.group(4)),
                                 "this_phase": float(m.group(7)), "t": float(m.group(8))}
            cur["ph_end_t"][ph] = float(m.group(8))
            continue
        m = RE_CYC.match(line)
        if m:
            rec = {"k": int(m.group(3)), "mass": float(m.group(4)),
                   "inc": float(m.group(7)), "t": float(m.group(8))}
            (cur["fine_cycles"] if m.group(2) == "fine" else cur["tap_cycles"]).append(rec)
            continue
        m = RE_POLL.match(line)
        if m:
            cur["bulk_polls"].append({"mass": float(m.group(2)), "inc": float(m.group(5))})
            continue
        m = RE_SETTLED.match(line)
        if m:
            cur["settled"] = {"mass": float(m.group(1)), "inc": float(m.group(4))}
            continue
        if line.startswith("DOSE,"):
            parts = line.split(",")
            d = dict(zip(DOSE_FIELDS, parts[1:11]))
            d["block"] = parts[11] if len(parts) > 11 else ""
            d.update(cur)
            doses.append(d)
            cur = None
    parse_log.partial = cur   # a dose started but never finished in the log (interrupted capture)
    return doses


def run_info(run_dir):
    js = glob.glob(os.path.join(run_dir, "run_*.json"))
    d = json.load(open(js[0]))
    qc = d.get("qc") or {}
    return d, qc


def load_all():
    rows = []
    for run_dir in sorted(glob.glob(os.path.join(BAT, "2026*"))):
        run = os.path.basename(run_dir)
        if run.endswith("_preflight"):
            continue
        d, qc = run_info(run_dir)
        powder = run.split("_", 1)[1]
        logs = glob.glob(os.path.join(run_dir, "raw_serial_*.log"))
        partial = None
        if logs:
            doses = parse_log(logs[0])
            partial = parse_log.partial
            src = os.path.relpath(logs[0], ROOT)
        else:
            dc = glob.glob(os.path.join(run_dir, "doses_*.csv"))
            doses = []
            for r in csv.DictReader(open(dc[0])):
                r = dict(r)
                r.update({"phases": {}, "fine_cycles": [], "tap_cycles": [], "bulk_polls": [],
                          "settled": None, "ph_end_t": {}, "bulk_started": None, "order": []})
                doses.append(r)
            src = os.path.relpath(dc[0], ROOT) if dc else ""
        rnd = 1 if run < "20260901" else 2
        for x in doses:
            x["run"] = run
            x["powder"] = "salt" if powder == "salt-demo" else powder
            x["round"] = rnd
            x["src"] = src
            x["qc_valid"] = bool(qc.get("valid_for_cross_powder_comparison"))
            x["qc_verdict"] = qc.get("verdict")
            x["reconstructed"] = False
            rows.append(x)
        # calcium lactate round 2: sixth dose reconstructed in the run JSON amendment
        if run == "20260909T225206Z_calcium-lactate":
            note = " ".join(a.get("detail", "") for a in d.get("amendments", []))
            m = re.search(r"delivered ~(\d\.\d+) g, error ~(-?\d\.\d+) g", note)
            rec = {"run": run, "powder": "calcium-lactate", "round": 2, "n": "5",
                   "target_g": "0.2000", "dispensed_g": m.group(1), "error_g": m.group(2),
                   "status": "stalled", "elapsed_s": "nan", "auger_rev": "nan",
                   "taps": "nan", "phase_cycles": "",
                   "block": "H", "src": os.path.relpath(glob.glob(os.path.join(run_dir, "run_*.json"))[0], ROOT)
                   + " (amendment note) + raw log up to the interruption",
                   "qc_valid": True, "qc_verdict": "ok", "reconstructed": True}
            # phases as logged before the serial stream corrupted
            rec.update(partial)
            rec["last_logged_elapsed_s"] = max([c["t"] for c in partial["tap_cycles"] + partial["fine_cycles"]])
            fc = partial["phases"].get("fine", {}).get("cycles", 0)
            rec["phase_cycles"] = f"bulk:{1 if partial['bulk_started'] else 0};fine:{fc};tap:>={len(partial['tap_cycles'])}"
            rows.append(rec)
    return rows


EXCL_REASON = {
    "no-conveyance-auger-suspect": "nothing delivered, auger suspected",
    "no-tilt-servo-fault": "tilt servo failed",
    "doser-scale-unreadable": "balance could not be read",
    "outlet-misaligned": "outlet misaligned",
    "arching-no-feed": "powder caked in the tube",
    "demo": "demonstration run",
    "unreviewed": "demonstration run",
}


def limit_mg(target_g):
    t = round(target_g * 1000)
    return 0.10 * t if t < 100 else 0.05 * t


def main():
    rows = load_all()
    for r in rows:
        r["target_mg"] = round(float(r["target_g"]) * 1000)
        r["err_mg"] = round(float(r["error_g"]) * 1000, 1)
        r["disp_mg"] = round(float(r["dispensed_g"]) * 1000, 1)
        r["el"] = float(r["elapsed_s"])
        pc = r.get("phase_cycles") or ""
        bulk_cycles = int(re.search(r"bulk:(\d+)", pc).group(1)) if "bulk:" in pc else 0
        fine_cycles = int(re.search(r"fine:(\d+)", pc).group(1)) if re.search(r"fine:(\d+)", pc) else 0
        try:
            taps = float(r["taps"]); rev = float(r["auger_rev"])
        except ValueError:
            taps = rev = float("nan")
        moved = (bulk_cycles > 0) or (fine_cycles > 0) or (taps > 0) or (rev > 0) or r["reconstructed"]
        defined = r["status"] in ("ok", "overshoot", "stalled", "cycle-budget", "timeout")
        r["valid"] = bool(r["qc_valid"] and defined and moved and r["target_mg"] in (50, 200, 1000))
        if r["valid"]:
            r["excl"] = ""
        elif not r["qc_valid"]:
            r["excl"] = EXCL_REASON.get(r["qc_verdict"], r["qc_verdict"])
        elif r["target_mg"] not in (50, 200, 1000):
            r["excl"] = "demonstration run"
        else:
            r["excl"] = "undefined end / no actuation"
        lim = limit_mg(float(r["target_g"]))
        r["limit_mg"] = lim
        r["within"] = abs(r["err_mg"]) <= lim + 1e-9
        r["over_miss"] = (not r["within"]) and r["err_mg"] > 0
        # tap-phase time fraction
        pe = r["ph_end_t"]
        if "tap" in pe:
            t0 = pe.get("fine", pe.get("bulk", 0.0))
            r["tap_frac"] = (pe["tap"] - t0) / r["el"] if r["el"] > 0 else float("nan")
        else:
            r["tap_frac"] = 0.0 if r["phases"] or r["order"] is not None and len(r["order"]) else float("nan")
        # last step
        steps = []
        if r["phases"].get("bulk"):
            steps.append(("bulk", r["phases"]["bulk"]["this_phase"] * 1000, r["phases"]["bulk"]["t"]))
        for c in r["fine_cycles"]:
            steps.append(("fine", c["inc"] * 1000, c["t"]))
        for c in r["tap_cycles"]:
            steps.append(("tap", c["inc"] * 1000, c["t"]))
        r["last_step"] = steps[-1] if steps else None
        r["bulk_mg"] = r["phases"]["bulk"]["this_phase"] * 1000 if r["phases"].get("bulk") else None

    valid = [r for r in rows if r["valid"]]
    pretty = lambda x: f"{x:+.1f}"

    # --- per-dose dump ------------------------------------------------------
    with open(os.path.join(OUT, "recomputed_doses.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["run", "round", "powder", "n", "target_mg", "dispensed_mg", "error_mg", "status",
                    "elapsed_s", "phase_cycles", "valid", "excluded_reason", "within_limit",
                    "bulk_started", "bulk_mg", "tap_frac", "last_step_phase", "last_step_mg",
                    "reconstructed", "source"])
        for r in rows:
            ls = r["last_step"]
            w.writerow([r["run"], r["round"], r["powder"], r["n"], r["target_mg"], r["disp_mg"],
                        r["err_mg"], r["status"], r["elapsed_s"], r.get("phase_cycles"), r["valid"],
                        r["excl"], r["within"], r["bulk_started"],
                        "" if r["bulk_mg"] is None else round(r["bulk_mg"], 1),
                        "" if r["tap_frac"] != r["tap_frac"] else round(r["tap_frac"], 3),
                        ls[0] if ls else "", round(ls[1], 1) if ls else "",
                        r["reconstructed"], r["src"]])

    print("=== attempts / valid by target ===")
    for t in (50, 200, 1000):
        a = [r for r in rows if r["target_mg"] == t]
        v = [r for r in a if r["valid"]]
        wl = [r for r in v if r["within"]]
        miss = [r for r in v if not r["within"]]
        over = [r for r in miss if r["over_miss"]]
        tim = [r["el"] for r in wl]
        lab = defaultdict(int)
        for r in v:
            lab[r["status"]] += 1
        exc = defaultdict(int)
        for r in a:
            if not r["valid"]:
                exc[r["excl"]] += 1
        print(f"{t} mg: attempts {len(a)} valid {len(v)} within {len(wl)} misses {len(miss)} "
              f"overshoot-misses {len(over)} median time(within) {st.median(tim)} labels {dict(lab)} excl {dict(exc)}")
    other = [r for r in rows if r["target_mg"] not in (50, 200, 1000)]
    print("other targets:", [(r["run"], r["target_mg"], r["err_mg"]) for r in other])
    print("all attempts in data/battery:", len(rows), " valid:", len(valid),
          " within:", sum(r["within"] for r in valid))
    lab = defaultdict(int)
    for r in valid:
        lab[r["status"]] += 1
    print("all valid labels:", dict(lab))

    print("\n=== per powder / target ===")
    order = FREE + SLOW + NONE
    summ = []
    for t in (50, 200, 1000):
        for p in order:
            a = [r for r in rows if r["target_mg"] == t and r["powder"] == p]
            v = [r for r in a if r["valid"]]
            if not a:
                continue
            errs = [r["err_mg"] for r in v]
            tims = [r["el"] for r in v if r["el"] == r["el"]]
            lab = defaultdict(int)
            for r in v:
                lab[r["status"]] += 1
            exc = defaultdict(int)
            for r in a:
                if not r["valid"]:
                    exc[r["excl"]] += 1
            rec = dict(target=t, powder=p, attempts=len(a), valid=len(v),
                       within=sum(r["within"] for r in v),
                       ok=lab["ok"], over=lab["overshoot"], stall=lab["stalled"],
                       budget=lab["cycle-budget"], time=lab["timeout"],
                       mean=round(st.mean(errs), 2) if errs else None,
                       sd=round(st.stdev(errs), 2) if len(errs) > 1 else None,
                       med_time_recorded=st.median(tims) if tims else None,
                       n_time=len(tims),
                       rounds=",".join(sorted({str(r["round"]) for r in v})),
                       excl="; ".join(f"{k} ({n})" for k, n in exc.items()),
                       errs=" ".join(pretty(e) for e in errs),
                       times=" ".join(str(x) for x in tims))
            summ.append(rec)
            print(rec)
    with open(os.path.join(OUT, "recomputed_summary.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(summ[0].keys()))
        w.writeheader()
        w.writerows(summ)

    print("\n=== 1 g groups ===")
    g1 = [r for r in valid if r["target_mg"] == 1000]
    seven = [r for r in g1 if r["powder"] in FREE + ["carboxymethyl-cellulose"]]
    four = [r for r in g1 if r["powder"] not in FREE + ["carboxymethyl-cellulose"]]
    a1 = [r for r in rows if r["target_mg"] == 1000]
    print("seven: attempts", sum(r["powder"] in FREE + ["carboxymethyl-cellulose"] and r["powder"] != "barium-chloride" for r in a1),
          "valid", len(seven), "within", sum(r["within"] for r in seven),
          "labels", {s: sum(r["status"] == s for r in seven) for s in ("ok", "overshoot", "stalled", "cycle-budget", "timeout")})
    print("other four: attempts", sum(r["powder"] in ["white-rice-flour", "sodium-alginate", "silicon-325", "brown-rice-flour"] for r in a1),
          "valid", len(four), "within", sum(r["within"] for r in four),
          "labels", {s: sum(r["status"] == s for r in four) for s in ("ok", "overshoot", "stalled", "cycle-budget", "timeout")})
    stl = [r for r in g1 if r["status"] == "stalled"]
    print("1 g stalled:", len(stl), "of which within +-50 mg:", sum(r["within"] for r in stl))
    res = [r for r in g1 if r["powder"] in ("alsi10mg", "silicon-110-200", "sodium-sulfate")]
    print("research-relevant 1 g: n", len(res), "max|err|", max(abs(r["err_mg"]) for r in res),
          "median time", st.median(r["el"] for r in res),
          "mean|err|", round(st.mean(abs(r["err_mg"]) for r in res), 2),
          "rms", round((st.mean(r["err_mg"] ** 2 for r in res)) ** 0.5, 2))
    for p in ("salt", "calcium-lactate", "xanthan-gum", "carboxymethyl-cellulose"):
        s = [r for r in g1 if r["powder"] == p]
        print(f"  {p} 1 g: max|err| {max(abs(r['err_mg']) for r in s)} mean|err| {round(st.mean(abs(r['err_mg']) for r in s), 2)} "
              f"rms {round((st.mean(r['err_mg'] ** 2 for r in s)) ** 0.5, 2)}")
    for p in ("white-rice-flour", "sodium-alginate"):
        s = [r for r in g1 if r["powder"] == p]
        print(f"{p} 1 g: mean shortfall % {round(-st.mean(r['err_mg'] for r in s) / 10, 2)}; "
              f"per-dose % {[round(-r['err_mg'] / 10, 1) for r in s]}; times {[r['el'] for r in s]} "
              f"(min {[round(r['el'] / 60, 2) for r in s]}); fine cycles {[r['phases'].get('fine', {}).get('cycles') for r in s]}")
    print("excluded 1 g attempts on the seven:", [(r["run"], r["err_mg"], r["excl"]) for r in a1
                                                   if not r["valid"] and r["powder"] in FREE + ["carboxymethyl-cellulose"]])

    print("\n=== small targets ===")
    small = [r for r in valid if r["target_mg"] in (50, 200)]
    ff = [r for r in small if r["powder"] in FREE]
    ffmiss = [r for r in ff if not r["within"]]
    print("free-flowing small doses", len(ff), "misses", len(ffmiss), "overshoot misses",
          sum(r["over_miss"] for r in ffmiss), [(r["powder"], r["target_mg"], r["err_mg"]) for r in ffmiss if not r["over_miss"]])
    for t in (50, 200):
        print(f"{t} mg 3/3 within:", [p for p in order if sum(1 for r in small if r['powder'] == p and r['target_mg'] == t and r['within']) == 3])
    bulk = [r for r in small if r["bulk_started"]]
    print("small valid doses with a bulk spin:", len(bulk), "of", len(small),
          "; bulk mass mg:", sorted(round(r["bulk_mg"], 1) for r in bulk if r["bulk_mg"] is not None),
          "; start to-go g:", sorted({r.get("bulk_start_togo") for r in bulk if r.get("bulk_start_togo") is not None}))
    for r in bulk:
        print("   ", r["run"], r["n"], r["target_mg"], "bulk_mg", None if r["bulk_mg"] is None else round(r["bulk_mg"], 1),
              "start to-go", r.get("bulk_start_togo"), "polls", [round(p["mass"] * 1000, 1) for p in r["bulk_polls"]],
              "settled", r["settled"])

    # one 45-degree turn: fine-phase cycle increments
    def fine_incs(rs):
        return [c["inc"] * 1000 for r in rs for c in r["fine_cycles"]]
    for label, rs in (("all valid, all targets", valid), ("valid 50+200 mg", small)):
        fi = fine_incs([r for r in rs if r["powder"] in FREE])
        si = fine_incs([r for r in rs if r["powder"] in SLOW])
        si4 = fine_incs([r for r in rs if r["powder"] in SLOW + ["silicon-325"]])
        print(f"45-deg turn median ({label}): free {st.median(fi):.1f} mg (n={len(fi)}), slow {st.median(si):.1f} (n={len(si)}),"
              f" slow+Si325 {st.median(si4):.1f} (n={len(si4)})")
    fw = fine_incs([r for r in valid if r["powder"] in FREE and r["round"] == 2])
    print(f"45-deg turn median free-flowing round 2 all targets: {st.median(fw):.1f} (n={len(fw)})")

    # last step of 50 mg doses
    for label, grp in (("free", FREE), ("slow", SLOW)):
        s = [r for r in small if r["target_mg"] == 50 and r["powder"] in grp]
        ls = [r["last_step"][1] for r in s if r["last_step"]]
        print(f"last step 50 mg {label}: n={len(ls)} median {st.median(ls):.1f} min {min(ls):.1f} max {max(ls):.1f}; "
              + ", ".join(f"{r['powder'][:6]}#{r['n']}:{r['last_step'][0]}{r['last_step'][1]:+.1f}" for r in s))
    s = [r for r in small if r["powder"] in SLOW]
    ls = [r["last_step"][1] for r in s if r["last_step"]]
    print(f"last step slow powders 50+200 mg: max {max(ls):.1f}")

    # tap-phase fraction among doses within limit
    for t in (50, 200, 1000):
        w_ = [r for r in valid if r["target_mg"] == t and r["within"] and r["tap_frac"] == r["tap_frac"]]
        print(f"tap fraction within-limit {t} mg: median {100 * st.median(r['tap_frac'] for r in w_):.1f}% (n={len(w_)})")

    # Fig S dose traces (b): AlSi10Mg 200 mg median-time dose
    a2 = sorted([r for r in valid if r["powder"] == "alsi10mg" and r["target_mg"] == 200], key=lambda r: r["el"])
    mid = a2[1]
    tapm = [c["mass"] * 1000 for c in mid["tap_cycles"]]
    print("\nAlSi10Mg 200 mg median-time dose:", mid["n"], mid["el"], "bulk start to-go", mid.get("bulk_start_togo"),
          "tap readings before last: min %.1f max %.1f; last %.1f" % (min(tapm[:-1]), max(tapm[:-1]), tapm[-1]),
          "; earlier readings within band:", [x for x in tapm[:-1] if abs(x - 200) <= 5])
    a5 = sorted([r for r in valid if r["powder"] == "alsi10mg" and r["target_mg"] == 50], key=lambda r: r["el"])
    print("AlSi10Mg 50 mg median-time dose:", a5[1]["n"], a5[1]["el"], "fine incs",
          [round(c["inc"] * 1000, 1) for c in a5[1]["fine_cycles"]])
    for p in ("alsi10mg", "white-rice-flour"):
        for t in (50, 200, 1000):
            s = sorted([r for r in valid if r["powder"] == p and r["target_mg"] == t], key=lambda r: r["el"])
            print(f"  trace panel {p} {t} mg: median-time dose run {s[1]['run']} n={s[1]['n']} t={s[1]['el']}")

    # two zero-revolution 50 mg doses
    z = [r for r in valid if r["target_mg"] == 50 and float(r["auger_rev"]) == 0 and float(r["taps"]) == 0]
    print("\nvalid 50 mg doses with 0 auger rev and 0 taps:", [(r["run"], r["n"], r["disp_mg"], r["status"],
                                                             r["bulk_started"], r.get("phase_cycles")) for r in z])
    # ranges
    print("round-2 run dates:", sorted({r["run"][:8] for r in rows if r["round"] == 2}))
    print("round-2 valid run dates:", sorted({r["run"][:8] for r in valid if r["round"] == 2}))


if __name__ == "__main__":
    main()
