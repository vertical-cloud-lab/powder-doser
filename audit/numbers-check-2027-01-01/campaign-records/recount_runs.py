"""Independent recount of the test-campaign records (runs, protocols, records, doses,
prompts, settings) straight from data/battery/<run>/ raw serial logs, falling back to
the run JSON only where no raw log survives.

Run from the repo root:
    python audit/numbers-check-2027-01-01/campaign-records/recount_runs.py

Reads committed files only; writes nothing.
"""
import collections
import glob
import json
import os
import re

ROOT = "data/battery"


def parse_raw(path):
    """Return META dict, trial rows (block, tilt, phase, trial, flag), dose rows,
    prompts, free-text lines."""
    meta, trials, doses, prompts, text = {}, [], [], [], []
    with open(path, errors="replace") as fh:
        for line in fh:
            line = line.rstrip("\r\n")
            if line.startswith("META,"):
                parts = line.split(",", 2)
                if len(parts) == 3:
                    meta.setdefault(parts[1], parts[2])
            elif line.startswith("CSV,"):
                p = line.split(",")
                trials.append(dict(block=p[1], tilt=float(p[2]), phase=p[3],
                                   trial=int(p[4]), flag=p[10] if len(p) > 10 else ""))
            elif line.startswith("DOSE,"):
                p = line.split(",")
                block = p[11] if len(p) > 11 and p[11] in ("G", "H") else "G"
                doses.append(dict(n=int(p[1]), target_g=float(p[2]), dispensed_g=float(p[3]),
                                  status=p[5], block=block))
            elif line.startswith("PROMPT,"):
                prompts.append(line[len("PROMPT,"):])
            else:
                text.append(line)
    return meta, trials, doses, prompts, text


def stall_prompts_from_flags(trials):
    """Rebuild the firmware's 'hopper empty?' prompts from lowflow flags (v1 rule:
    4 consecutive lowflow rows of C rotation or E refeed within one tilt; after the
    unattended default 'keep', stall checking stops for that tilt)."""
    n = 0
    seg = collections.defaultdict(list)
    for t in trials:
        if (t["block"] == "C" and t["phase"] == "rotation") or (
                t["block"] in ("E", "F") and t["phase"] == "refeed"):
            seg[(t["block"], t["tilt"])].append(t["flag"] == "lowflow")
    for flags in seg.values():
        streak = 0
        for f in flags:
            streak = streak + 1 if f else 0
            if streak >= 4:
                n += 1
                break  # 'keep' switches stall checking off for this tilt
    return n


def main():
    runs = []
    for d in sorted(glob.glob(os.path.join(ROOT, "2026*"))):
        name = os.path.basename(d)
        m = re.match(r"(\d{8}T\d{6}Z)_(.*)", name)
        stamp, powder = m.group(1), m.group(2)
        round_ = 1 if stamp[4:6] == "08" else 2
        raws = [f for f in glob.glob(d + "/raw_serial_*.log")]
        jsons = [f for f in glob.glob(d + "/run_*.json")]
        j = json.load(open(jsons[0])) if jsons else {}
        r = dict(run=name, stamp=stamp, round=round_, powder=powder,
                 source="raw" if raws else ("json" if jsons else "none"))
        qc = j.get("qc") or {}
        r["verdict"] = qc.get("verdict")
        r["valid"] = qc.get("valid_for_cross_powder_comparison")
        r["status"] = j.get("status")
        r["started_utc"] = j.get("started_utc")
        if raws:
            meta, trials, doses, prompts, text = parse_raw(raws[0])
            r["blocks"] = meta.get("blocks")
            r["attended"] = meta.get("attended")
            r["meta"] = meta
            r["c_tilt_prompts"] = sum(1 for p in prompts if p.startswith("block C at tilt"))
            r["stall_prompts_logged"] = sum(1 for p in prompts if "hopper empty?" in p)
            r["stall_prompts"] = r["stall_prompts_logged"]
            r["dose_block_prompts"] = sum(1 for p in prompts if re.match(r"block [GH] \(", p))
            r["after_dose_prompts"] = sum(1 for p in prompts if re.search(r"dose \d+ done", p))
            r["f_skip_logged"] = any("skipping block F" in t for t in text)
            r["tare_lines"] = [t for t in text if "tare" in t.lower()]
        else:
            p = j.get("parameters") or {}
            trials = [dict(block=t["block"], tilt=float(t["tilt_deg"]), phase=t["phase"],
                           trial=int(t["trial"]), flag=t.get("flag") or "")
                      for t in (j.get("trials") or [])]
            doses = [dict(n=x["n"], target_g=x["target_g"], dispensed_g=x["dispensed_g"],
                          status=x["status"], block=x.get("block") or "G")
                     for x in (j.get("doses") or [])]
            r["blocks"] = p.get("blocks")
            r["attended"] = p.get("attended")
            r["meta"] = p
            r["c_tilt_prompts"] = None
            r["stall_prompts_logged"] = None
            r["stall_prompts"] = stall_prompts_from_flags(trials) if trials else 0
            r["dose_block_prompts"] = None
            r["after_dose_prompts"] = None
            r["f_skip_logged"] = (p.get("vib") == "unavailable") if "F" in (p.get("blocks") or "") else None
        r["trials_by_block"] = collections.Counter(t["block"] for t in trials)
        r["doses_by_block"] = collections.Counter(x["block"] for x in doses)
        r["doses"] = doses
        r["trials"] = trials
        runs.append(r)

    # ---- per-run listing -------------------------------------------------------
    print("RUN LIST (folder, round, source, blocks, trials by block, doses by block, verdict, valid)")
    for r in runs:
        print(r["run"], r["round"], r["source"], r["blocks"], dict(r["trials_by_block"]),
              dict(r["doses_by_block"]), r["verdict"], r["valid"], "attended=" + str(r["attended"]))
    print()
    nrun = len(runs)
    print("folders:", nrun, " round1:", sum(r["round"] == 1 for r in runs),
          " round2:", sum(r["round"] == 2 for r in runs))
    print("first/last start round1:", min(r["stamp"] for r in runs if r["round"] == 1),
          max(r["stamp"] for r in runs if r["round"] == 1))
    print("first/last start round2:", min(r["stamp"] for r in runs if r["round"] == 2),
          max(r["stamp"] for r in runs if r["round"] == 2))
    print("runs with no raw serial log but a run JSON:",
          [r["run"] for r in runs if r["source"] == "json"])
    print("runs with neither:", [r["run"] for r in runs if r["source"] == "none"])
    print()

    # ---- protocol table ------------------------------------------------------------
    # "screened" = run JSON qc.valid_for_cross_powder_comparison is True
    print("PROTOCOL RECORDS (runs asking R1/R2, runs with records, records, records from qc-valid runs)")
    for b in "ABCDEFGH":
        ask1 = sum(1 for r in runs if r["round"] == 1 and r["blocks"] and b in r["blocks"])
        ask2 = sum(1 for r in runs if r["round"] == 2 and r["blocks"] and b in r["blocks"])
        key = "doses_by_block" if b in "GH" else "trials_by_block"
        with_rec = sum(1 for r in runs if r[key].get(b, 0) > 0)
        recs = sum(r[key].get(b, 0) for r in runs)
        recs_valid = sum(r[key].get(b, 0) for r in runs if r["valid"])
        print(f"  {b}: ask R1={ask1} R2={ask2} with_records={with_rec} records={recs} "
              f"records_from_valid_runs={recs_valid}")
    # calcium lactate round 2: sixth dose reconstructed in amendments
    print("  note: 20260909T225206Z_calcium-lactate records 5 DOSE rows; its amendment says six "
          "doses ran (dose 5 reconstructed from the trace).")
    print()

    # ---- doses --------------------------------------------------------------------
    nd = sum(len(r["doses"]) for r in runs)
    print("DOSE rows recorded (raw DOSE lines or JSON doses):", nd,
          "  R1:", sum(len(r["doses"]) for r in runs if r["round"] == 1),
          "  R2:", sum(len(r["doses"]) for r in runs if r["round"] == 2))
    print("  + 1 reconstructed (calcium lactate R2 dose 5) =", nd + 1)
    print()

    # ---- prompts --------------------------------------------------------------------
    rawruns = [r for r in runs if r["source"] == "raw"]
    print("PROMPTS in raw logs:")
    print("  C-tilt empty-cup prompts:", sum(r["c_tilt_prompts"] for r in rawruns),
          " (raw logs with C:", sum(1 for r in rawruns if r["trials_by_block"].get("C")), ")")
    print("  runs with C trials (raw+json):", sum(1 for r in runs if r["trials_by_block"].get("C")),
          " -> C tilts:", sum(len({t['tilt'] for t in r['trials'] if t['block'] == 'C'}) for r in runs))
    print("  dose block-start prompts:", sum(r["dose_block_prompts"] for r in rawruns),
          " after-dose prompts:", sum(r["after_dose_prompts"] for r in rawruns))
    print("  hopper-empty prompts logged:", sum(r["stall_prompts_logged"] for r in rawruns),
          " reconstructed for JSON-only runs:",
          {r["run"]: r["stall_prompts"] for r in runs if r["source"] == "json"},
          " total:", sum(r["stall_prompts"] for r in runs))
    # check the reconstruction rule reproduces the logged prompts on raw runs
    mism = [(r["run"], r["stall_prompts_logged"], stall_prompts_from_flags(r["trials"]))
            for r in rawruns if r["stall_prompts_logged"] != stall_prompts_from_flags(r["trials"])]
    print("  rule check on raw runs (logged vs rebuilt), mismatches:", mism)
    print()

    # ---- unattended -----------------------------------------------------------------
    print("attended values:", collections.Counter(str(r["attended"]) for r in runs))
    print("F requested:", [r["run"] for r in runs if r["blocks"] and "F" in r["blocks"]])
    print("F skip logged:", {r["run"]: r["f_skip_logged"] for r in runs if r["blocks"] and "F" in r["blocks"]})
    print("F trial rows:", sum(r["trials_by_block"].get("F", 0) for r in runs))
    print()

    # ---- settings -------------------------------------------------------------------
    keys = ["tilts_deg", "baseline_reads", "hold_s", "rotation_trials", "rotation_step_deg",
            "rotation_rpm", "speed_rpms", "speed_revs", "tap_tilts", "tap_trials",
            "taps_per_point", "refeed_deg", "vib_bursts", "dose_repeats", "dose_target_g",
            "dose_h_targets_g", "dose_h_repeats", "config.TAP_ON_MS"]
    print("SETTINGS across runs (value: count of runs)")
    for k in keys:
        c = collections.Counter(str(r["meta"].get(k)) for r in runs if r["meta"])
        print(f"  {k}: {dict(c)}")
    tiltsA = collections.Counter(t["tilt"] for r in runs for t in r["trials"] if t["block"] == "A")
    tiltsD = collections.Counter(t["tilt"] for r in runs for t in r["trials"] if t["block"] == "D")
    print("  A trial tilts:", dict(tiltsA), " D trial tilts:", dict(tiltsD))
    # per-run per-block trial counts
    print("  per-run trial counts by block:",
          collections.Counter(tuple(sorted(r["trials_by_block"].items())) for r in runs if r["trials"]))
    # G/H dose targets
    tg = collections.Counter((x["block"], x["target_g"]) for r in runs for x in r["doses"])
    print("  dose (block, target) counts:", dict(tg))
    print()

    # ---- feed checks (preflight records) ----------------------------------------------
    n_pre = 0
    for r in runs:
        d = os.path.join(ROOT, r["run"])
        has = bool(glob.glob(d + "/*preflight*"))
        for f in glob.glob(d + "/run_*.json"):
            if json.load(open(f)).get("preflight"):
                has = True
        n_pre += has
    print("runs with a recorded feed check (preflight in run JSON or a preflight file):", n_pre,
          "of", len(runs))

    # ---- auger loads implied by run order -----------------------------------------------
    # one load whenever the auger differs from the previous run's; brown rice flour's
    # 5 Aug 18:53 run used a second auger ("auger2" files in that folder)
    loads, prev = 0, None
    for r in runs:
        p = r["powder"].replace("_preflight", "").replace("-demo", "")
        if r["run"].startswith("20260805T185305Z"):
            p = "brown-rice-flour#2"
        if p != prev:
            loads += 1
        prev = p
    print("auger loads needed by run order:", loads)


if __name__ == "__main__":
    main()
