"""Independent recomputation of the AlSi10Mg 8 g charge and the Al 4047 atomizer doses
(main.tex Section "Dosing for the alloy workflow", Experimental "Atomizer doses",
Fig. "How a dose runs" caption, abstract/conclusions; si.tex Section "Al 4047 atomizer
doses" with Tables tbl:al4047 and tbl:al4047charges) from the raw records.

The raw records are not on main; paper/v2/data/al4047/trials.csv points to them on two
source branches. They are read here with `git show <commit>:<path>` from the branch-head
commits below (committed objects; nothing is checked out or written):

  S164 = 1eafcdf  (origin/claude/issue-164-20260922-1928; PR #166)
         data/opt/production-alsi10mg/            (AlSi10Mg 8 g, trial 64714f7c, 29 Sep)
         data/opt/production-al4047-9fxeqt/       (Al 4047 8 g charge, 30 Sep)
  S186 = 057ad4b  (origin/claude/issue-186-20261021-0134; issue #186)
         data/opt/production-al4047-atomizer-cups/ (7.5 and 15 wt% cups, 19-20 Oct)

Operator-side masses (cup 32.5074 g, plug 4.995 g computed, cup+plug 37.2151 g,
cup+plug+powder 42.5053 g, 10.3 mg leak) exist only in the source READMEs (summary-only).

Run from the repository root:
    python audit/numbers-check-2027-01-01/alloy-composition/recompute_al4047.py
"""
import json
import re
import statistics as st
import subprocess

S164 = "1eafcdf942232993cec97c0f7ff3c8c38ecad40e"
S186 = "057ad4b751dedc999f0f99c44c2df10a4d9a8e4b"
ALSI = "data/opt/production-alsi10mg/zero"
A9 = "data/opt/production-al4047-9fxeqt/zero"
CUPS = "data/opt/production-al4047-atomizer-cups/zero"

UUID = {
    "64714f7c": (S164, ALSI, "64714f7c-c9ed-4ebe-887f-87a7e9bc16b0"),
    "3e7490c2": (S164, A9, "3e7490c2-60f6-40d1-ad53-b4bede3de8be"),
    "de4dd913": (S164, A9, "de4dd913-beca-41af-b61c-574960aacda6"),
    "56a01060": (S164, A9, "56a01060-e9d2-493a-9ea5-79ef3300605e"),
    "a5fdadaa": (S186, CUPS, "a5fdadaa-d609-40bf-9316-af67b75a9b1f"),
    "b13e5997": (S186, CUPS, "b13e5997-8beb-4658-a0cc-859a1eea635b"),
    "f6a3403f": (S186, CUPS, "f6a3403f-d381-4824-869e-82675832a916"),
    "cb3096e9": (S186, CUPS, "cb3096e9-a8d3-402c-a0ba-e034f0d8c2af"),
    "d737cec5": (S186, CUPS, "d737cec5-448b-4ffe-aa61-eb84d6eb8d9d"),
    "9480b818": (S186, CUPS, "9480b818-2e94-4356-a7d7-bbf36dec28b3"),
    "5851b6d6": (S186, CUPS, "5851b6d6-805c-49cd-919a-e28add9b6d19"),
}


def show(commit, path):
    return subprocess.run(["git", "show", f"{commit}:{path}"], check=True,
                          capture_output=True, text=True).stdout


def serial(key):
    c, d, u = UUID[key]
    return show(c, f"{d}/serial_{u}.log")


def trial(key):
    c, d, u = UUID[key]
    return json.loads(show(c, f"{d}/trial_{u}.json"))


def result(log):
    for line in log.splitlines():
        if line.startswith("RESULT "):
            return json.loads(line[7:])
    return None


def aim(log):
    m = re.search(r"^>> g ([0-9.]+)", log, re.M)
    return float(m.group(1)) if m else None


def baseline_mg(log):
    m = re.search(r"tared: baseline ([+-][0-9.]+) mg", log)
    return float(m.group(1)) if m else None


def telemetry(tr):
    t = tr.get("telemetry") or {}
    hdr = t.get("header", "").split(",")
    out = []
    for r in t.get("rows", []):
        p = r.split(",")
        try:
            out.append((float(p[hdr.index("t_s")]), float(p[hdr.index("m_g")]), p[hdr.index("phase")],
                        float(p[hdr.index("rpm_cmd")]) if p[hdr.index("rpm_cmd")] else None))
        except (ValueError, IndexError):
            pass
    return out


def bulk_polls(log):
    """[phase 1 bulk] poll N (...): mass X / T g (...), elapsed E s  ->  [(E, X)]"""
    pat = re.compile(r"\[phase 1 bulk\] poll \d+ \(\w+\): mass ([-0-9.]+) / [0-9.]+ g .*elapsed ([0-9.]+) s")
    return [(float(m.group(2)), float(m.group(1))) for m in map(pat.search, log.splitlines()) if m]


def m_at(series, t):
    """mass at the first sample with time >= t (series of (t, m))"""
    for tt, mm in series:
        if tt >= t:
            return tt, mm
    return series[-1]


def readback_sessions(text):
    """Split a readback log into sessions: [(header, [(kind, value)])], kind in
    cmd / ST / US / STABLE / DOSE."""
    sessions = []
    cur = None
    for line in text.splitlines():
        if line.startswith("--- session "):
            cur = [line, []]
            sessions.append(cur)
            continue
        if cur is None:
            continue
        if line.startswith("--- "):
            cur[0] += " " + line
        m = re.match(r"\[scale\] (ST|US) ([-0-9.]+) g", line)
        if m:
            cur[1].append((m.group(1), float(m.group(2))))
            continue
        m = re.match(r"STABLE ([-0-9.]+)", line)
        if m:
            cur[1].append(("STABLE", float(m.group(1))))
            continue
        m = re.match(r">> (r|t|a) ?([-0-9.]*)", line)
        if m:
            cur[1].append(("cmd", m.group(1) + m.group(2)))
    return sessions


def p(label, value, note=""):
    print(f"  {label:58s} {value}{('   # ' + note) if note else ''}")


def main():
    print("== AlSi10Mg 8 g charge, trial 64714f7c (29 Sep 2026)")
    log = serial("64714f7c"); tr = trial("64714f7c"); R = result(log)
    p("aim (g)", aim(log))
    p("status / settled_final_g / error_mg", f"{R['status']} / {tr['outcomes']['settled_final_g']} / {R['error_mg']}")
    p("t_total_s", R["t_total_s"])
    p("started / ended UTC (trial doc)", f"{tr['started_utc']} / {tr['ended_utc']}")
    p("profile", tr["covariates"]["profile_source"]["campaign_id"] + " " + tr["covariates"]["profile_source"]["label"])

    print("\n== Al 4047 8 g charge (30 Sep 2026)")
    # 3e7490c2: no RESULT; mass from the 21:20 readback, net of the +1.3 mg tare baseline
    log = serial("3e7490c2")
    polls = bulk_polls(log)
    rb = readback_sessions(show(S164, f"{A9}/serial_readback_20260930.log"))
    r1 = [v for k, v in rb[0][1] if k in ("ST", "US")]
    r2 = [v for k, v in rb[1][1] if k in ("ST", "US")]
    b1 = baseline_mg(log) / 1000
    d1 = st.mean(r1) - b1
    p("3e7490c2 aim / RESULT", f"{aim(log)} / {result(log)}")
    p("3e7490c2 first bulk poll elapsed, last poll (elapsed, mass)", f"{polls[0][0]} s, {polls[-1]}")
    p("3e7490c2 MemoryError line present", "MemoryError" in log)
    p("3e7490c2 readback 21:20 (g)", f"{r1}, baseline {b1*1000:+.1f} mg")
    p("3e7490c2 delivered = mean(readback) - baseline", f"{d1:.5f}")
    log = serial("de4dd913"); R = result(log)
    b2 = baseline_mg(log) / 1000
    d2_med = st.median(r2) - b2
    d2_mean = st.mean(r2) - b2
    p("de4dd913 aim (= 8 - 3.4905?)", f"{aim(log)}  (8 - {d1:.4f} = {8 - d1:.4f})")
    p("de4dd913 status / RESULT final_g / t_total", f"{R['status']} / {R['final_g']} / {R['t_total_s']}")
    bulk_end = re.search(r"\[phase 1 bulk\] settled: mass ([0-9.]+)", log).group(1)
    fine_end = re.search(r"\[trickle\] halted.*?settled at ([0-9.]+) g", log).group(1)
    p("de4dd913 bulk settled / fine settled / tap end (g)", f"{bulk_end} / {fine_end} / {R['final_g']}")
    polls = bulk_polls(log)
    rates = []
    for t0 in range(int(polls[0][0]) + 20, int(polls[-1][0]) - 30, 30):
        (ta, ma), (tb, mb) = m_at(polls, t0), m_at(polls, t0 + 30)
        rates.append(round((mb - ma) / (tb - ta) * 1000, 1))
    p("de4dd913 bulk rate in 30 s windows from 20 s (mg/s)", rates)
    p("de4dd913 bulk average (mg/s)", f"{float(bulk_end) / R['t_bulk_s'] * 1000:.1f} over t_bulk_s {R['t_bulk_s']}")
    p("de4dd913 readback 21:48 (g)", f"{r2}, baseline {b2*1000:+.2f} mg")
    p("de4dd913 delivered = median / mean(readback) - baseline", f"{d2_med:.5f} / {d2_mean:.5f}")
    p("de4dd913 mass gained after bulk (fine+tap phases, mg)",
      f"fine {(float(fine_end) - float(bulk_end))*1000:.1f}, tap {(R['final_g'] - float(fine_end))*1000:.1f}, "
      f"to readback {(d2_med - float(bulk_end))*1000:.1f}")
    log = serial("56a01060"); R = result(log); tr = trial("56a01060")
    p("56a01060 aim (= 8 - 3.4905 - 4.1906?)", f"{aim(log)}  (8 - 3.4905 - 4.1906 = {8 - 3.4905 - 4.1906:.4f})")
    p("56a01060 status / settled_final_g / t_total_s", f"{R['status']} / {tr['outcomes']['settled_final_g']} / {R['t_total_s']}")
    tot = d1 + d2_med + tr["outcomes"]["settled_final_g"]
    tot_mean = d1 + d2_mean + tr["outcomes"]["settled_final_g"]
    p("charge total (median-based / mean-based) (g)", f"{tot:.5f} / {tot_mean:.5f}")
    p("charge total with rounded parts 3.4905+4.1906+0.3199", f"{3.4905 + 4.1906 + 0.3199:.4f}")

    print("\n== 7.5 wt% cup (19-20 Oct 2026)")
    tgt75 = 0.075 / 0.925 * (32.5074 + 4.995)
    p("target 0.075/0.925*(32.5074+4.995) (summary-only inputs)", f"{tgt75:.5f}")
    for k in ("a5fdadaa", "b13e5997", "f6a3403f"):
        log = serial(k); R = result(log); tr = trial(k)
        pe = tr.get("parameters_executed") or {}
        rev = R["auger_rev"]; tb = R["t_bulk_s"]
        p(f"{k} aim / status / final_g / t_total", f"{aim(log)} / {R['status']} / {R['final_g']} / {R['t_total_s']}")
        p(f"{k} tilt, rpm (rev/t_bulk), taps/s (taps/t_bulk), taper_g",
          f"{pe.get('bulk_tilt_deg')}, {rev / tb * 60:.1f}, {R['taps'] / tb:.2f}, {pe.get('bulk_taper_start_g')}")
    tel = telemetry(trial("a5fdadaa"))
    t0 = tel[0][0]
    t6, m6 = m_at([(a, b) for a, b, _, _ in tel], t0 + 6.2)
    p("a5fdadaa mass 6 s after the first poll (mg)", f"{m6*1000:.1f} at t={t6}")
    p("a5fdadaa rate after that to the end (mg/s)", f"{(tel[-1][1] - m6) / (tel[-1][0] - t6) * 1000:.2f}")
    rb19 = readback_sessions(show(S186, f"{CUPS}/serial_readback_20261019.log"))
    rb20 = readback_sessions(show(S186, f"{CUPS}/serial_readback_20261020.log"))
    p("a5fdadaa stable reads 10-19 23:30", [v for k, v in rb19[1][1] if k == "ST"])
    last_before_b13 = [v for k, v in rb20[2][1] if k == "ST"][-1]
    p("a5fdadaa last read before b13e5997's tare (10-20 01:18 session)", last_before_b13)
    b13_read = [v for s in rb20 if "01:22:57" in s[0] for k, v in s[1] if k == "ST"]
    f6_read = [v for s in rb20 if "01:26:18" in s[0] for k, v in s[1] if k == "ST"]
    p("b13e5997 reads over its tare (01:22)", sorted(set(b13_read)))
    p("f6a3403f reads over its tare (01:26)", sorted(set(f6_read)))

    # reverse session 10-20b
    rb = readback_sessions(show(S186, f"{CUPS}/serial_readback_20261020b.log"))
    first = [v for k, v in rb[0][1] if k == "ST"]
    p("10-20b takeover stable read over f6a3403f's tare", first[-1])
    # walk every command with the read after it
    seq = []  # (session, cmd, read_after)
    for sess in rb:
        pend = None
        for k, v in sess[1]:
            if k == "cmd":
                pend = v
            elif k in ("ST", "US") and pend is not None:
                seq.append((sess[0][:45], pend, v)); pend = None
    # count reverse degrees until the first reverse half turn that adds >= 10 mg
    rev_deg = 0.0; prev = first[-1]; freed_at = None; added_before = None
    for s, cmd, v in seq:
        if cmd.startswith("r"):
            ang = float(cmd[1:])
            if ang < 0:
                if v - prev >= 0.010 and freed_at is None:
                    freed_at = rev_deg / 360
                    added_before = prev - first[-1]
                rev_deg += -ang
        prev = v
    p("reverse turns before the first half turn adding >=10 mg", f"{freed_at:.2f} turns; added before it {added_before*1000:.1f} mg")
    # the 02:36:51 session: 30 half turns; increments per half turn
    sess = [x for x in seq if "02:36:51" in x[0]]
    reads = [first[-1]]
    inc = []
    last = None
    for s, cmd, v in sess:
        if cmd.startswith("r"):
            base = last if last is not None else None
        if cmd == "t":
            pass
        last = v
    half = [(cmd, v) for s, cmd, v in sess]
    # read after each t (end of a half turn + tap)
    after_t = [v for cmd, v in half if cmd == "t"]
    incs = [round((b - a) * 1000, 1) for a, b in zip([0.0099] + after_t[:-1], after_t)]
    p("02:36:51: per half turn + tap increments (mg)", incs)
    p("  first 14 half turns (7 turns) added (mg)", f"{sum(incs[:14]):.1f}; last 16 half turns (8 turns) {sum(incs[14:]):.1f} "
      f"= {sum(incs[14:]) / 8:.1f} mg/turn")
    # A/B test session 02:40:59: the rig_cmd 'wst' blocks (3+ consecutive reads with no
    # r/t/a command between them) separate the groups; take the last read of each block
    ab = [x for x in rb if "02:40:59" in x[0]][0][1]
    stable, run = [], []
    for k, v in ab + [("cmd", "end")]:
        if k in ("ST", "US"):
            run.append(v)
        else:
            if len(run) >= 3:
                stable.append(run[-1])
            run = []
    p("A/B stable reads (wst blocks)", stable)
    labels = ["4 tap bursts, no rotation", "forward + tap, 2 turns", "reverse + tap, 3 turns",
              "forward, no taps, 2 turns", "reverse, no taps, 3 turns"]
    turns = [0, 2, 3, 2, 3]
    for i, lab in enumerate(labels):
        add = (stable[i + 1] - stable[i]) * 1000
        p(f"  A/B {lab}", f"+{add:.1f} mg" + (f" = {add / turns[i]:.1f} mg/turn" if turns[i] else ""))
    # stepwise reverse dose
    out = show(S186, f"{CUPS}/dose_rev_20261020b.out")
    steps = [(float(m.group(1)), float(m.group(2))) for m in
             re.finditer(r"DOSE step \d+ ([-0-9.]+) deg: [0-9.]+ -> [0-9.]+ g \(\+?([-0-9.]+) mg\)", out)]
    halfs = [mg for deg, mg in steps if abs(deg + 180) < 1e-6]
    p("stepwise reverse dose: half turns n / min / median / max (mg)",
      f"{len(halfs)} / {min(halfs)} / {st.median(halfs)} / {max(halfs)} -> median {2*st.median(halfs):.0f} mg/turn")
    fin = [v for s in rb if "02:48:31" in s[0] for k, v in s[1] if k == "ST"]
    p("final stable reads after the stepwise dose (02:48-02:49)", sorted(set(fin)))
    cup75 = 0.0103 + last_before_b13 + 0.0029 + 2.8272
    p("cup ledger 0.0103 + a5fdadaa + b13e5997 + final(f6a3403f tare)", f"{cup75:.4f} (error {(cup75 - tgt75)*1000:+.2f} mg vs unrounded target)")
    p("hand-driven stepwise reverse dose added (2.8272 - 0.0080)", f"{2.8272 - 0.0080:.4f}")
    p("closed-loop share of the 7.5 wt% cup", f"{(0.2028 + 0.0029 + 0.0083) / cup75 * 100:.1f}% (0.2140 g)")
    p("composition 3.0432/(32.5074+4.995+3.0432)", f"{3.0432 / (32.5074 + 4.995 + 3.0432) * 100:.4f} wt%")

    print("\n== 15 wt% cup (20 Oct 2026)")
    tgt15 = 0.15 / 0.85 * 37.2151
    p("target 0.15/0.85*37.2151 (summary-only input)", f"{tgt15:.5f}")
    tels = {}
    for k in ("cb3096e9", "d737cec5", "9480b818", "5851b6d6"):
        log = serial(k); R = result(log); tr = trial(k)
        pe = tr.get("parameters_executed") or {}
        tel = telemetry(tr); tels[k] = tel
        ser = [(a, b) for a, b, _, _ in tel]
        t0 = ser[0][0]
        r20 = (m_at(ser, t0 + 20)[1] - ser[0][1]) / 20 * 1000
        late = [round((m_at(ser, t0 + a + 30)[1] - m_at(ser, t0 + a)[1]) / 30 * 1000, 2)
                for a in (60, 90, 120, 150, 180, 210) if t0 + a + 30 <= ser[-1][0]]
        p(f"{k} aim / status / final_g / t_total", f"{aim(log)} / {R['status']} / {R['final_g']} / {R['t_total_s']}")
        p(f"{k} taper_g / min_rpm / timeout", f"{pe.get('bulk_taper_start_g')} / {pe.get('bulk_min_rpm')} / {pe.get('dose_timeout_s')}")
        p(f"{k} first-20 s rate; 30 s rates from 60 s (mg/s)", f"{r20:.1f}; {late}")
    rbc = readback_sessions(show(S186, f"{CUPS}/serial_readback_20261020c.log"))
    after_cb = [v for s in rbc if "21:13:25" in s[0] for k, v in s[1] if k == "ST"]
    p("cb3096e9 stable reads after the dose (21:13)", sorted(set(after_cb)))
    end_c = [v for s in rbc if "21:29:13" in s[0] for k, v in s[1] if k == "ST"]
    p("last stable read after 0 deg steps and 25 deg turns (21:29)", end_c[-1])
    rev_end = [v for s in rbc if "21:18:06" in s[0] for k, v in s[1] if k in ("ST", "STABLE")]
    p("read after the 99 reverse unclog steps (21:26)", rev_end[-1])
    p("hand-driven gain over cb3096e9's tare: end - RESULT 2.2421", f"{(end_c[-1] - 2.2421)*1000:.1f} mg")
    p("  of which reverse at 0 deg (to 2.5716 from 2.2430)", f"{(rev_end[-1] - 2.2430)*1000:.1f} mg; from 2.5716 to end (fwd/rocking/25 deg) {(end_c[-1] - rev_end[-1])*1000:.1f} mg")
    # second reverse attempt (20 Oct, 21:13-21:26): did reversing at 0 deg clear the stall again?
    uo = show(S186, f"{CUPS}/unclog_dose_20261020c.out")
    us = [(float(m.group(1)), float(m.group(2)), float(m.group(3)), float(m.group(4))) for m in
          re.finditer(r"DOSE step \d+ ([-+0-9.]+) deg: ([0-9.]+) -> ([0-9.]+) g \(\+?([-0-9.]+) mg\)", uo)]
    rturns = sum(-d for d, a, b, x in us if d < 0) / 360
    hx = [x for d, a, b, x in us if abs(d + 180) < 1e-6]
    p("20 Oct evening unclog_dose.py: reverse turns / gain / mg per turn",
      f"{rturns:.1f} / {(us[-1][2] - us[0][1])*1000:.1f} mg / {(us[-1][2] - us[0][1])*1000/rturns:.1f} "
      f"(half-turn median {st.median(hx)} mg, max {max(hx)} mg) vs 50-83 mg/turn after the 10-20 unclog")
    d737 = [v for s in rbc if "21:36:19" in s[0] for k, v in s[1] if k == "ST"]
    f9 = [v for s in rbc if "21:40:24" in s[0] for k, v in s[1] if k == "ST"]
    p("d737cec5 reads over its tare (21:36)", d737)
    p("9480b818 reads over its tare (21:40-21:41)", f9)
    s3 = end_c[-1] + 2.2496 + 0.3901
    p("session sum 2.6723 + 2.2496 + 0.3901", f"{s3:.4f}; still to dispense {tgt15 - s3:.4f}")
    p("d737cec5 aim check 6.5674 - 2.6723 - 0.1", f"{6.5674 - 2.6723 - 0.1:.4f}")
    p("9480b818 aim check 6.5674 - 2.6723 - 2.2496 - 0.1", f"{6.5674 - 2.6723 - 2.2496 - 0.1:.4f}")
    rbd = readback_sessions(show(S186, f"{CUPS}/serial_readback_20261020d.log"))
    pre = [v for s in rbd[:2] for k, v in s[1] if k == "ST"]
    p("reads before 5851b6d6 over the operator's zero (22:12-22:15)", sorted(set(pre)))
    post = [v for s in rbd if ("22:20:05" in s[0] or "22:21:02" in s[0]) for k, v in s[1] if k == "ST"]
    p("reads after the top-up (22:20-22:21)", post)
    tu = show(S186, f"{CUPS}/topup_20261020d.out")
    tsteps = [float(m.group(1)) for m in re.finditer(r"DOSE step \d+ \+[0-9.]+ deg: [0-9.]+ -> [0-9.]+ g \(\+?([-0-9.]+) mg\)", tu)]
    p("top-up steps n / sum (mg)", f"{len(tsteps)} / {sum(tsteps):.1f}")
    tel = tels["5851b6d6"]; ser = [(a, b) for a, b, _, _ in tel]
    t0 = ser[0][0]
    tb, mb = m_at(ser, t0 + 4.3)
    p("5851b6d6 first 4.3 s (g)", f"{mb:.4f}")
    halt = trial("5851b6d6")["stop_events"][0]
    p("5851b6d6 average rate: settled/(t_total - t0), m_stop/(t_stop - t0), post-burst",
      f"{1.1028 / (48.07 - t0) * 1000:.1f}, {halt['m_stop_g'] / (halt['t_stop_s'] - t0) * 1000:.1f}, "
      f"{(halt['m_stop_g'] - mb) / (halt['t_stop_s'] - tb) * 1000:.1f} mg/s; over t_total {1.1028 / 48.07 * 1000:.1f}")
    rpm_hi = [(a, b, r) for a, b, _, r in tel if r is not None and r >= 86]
    if len(rpm_hi) > 2:
        p("5851b6d6 rate while rpm >= 86 (mg/s)", f"{(rpm_hi[-1][1] - rpm_hi[0][1]) / (rpm_hi[-1][0] - rpm_hi[0][0]) * 1000:.1f} "
          f"over {rpm_hi[0][0]}-{rpm_hi[-1][0]} s, mass {rpm_hi[0][1]:.3f}-{rpm_hi[-1][1]:.3f}")
    cup15 = 42.5053 - 37.2151 + 0.0765 + post[-1]
    p("cup ledger (42.5053-37.2151) + 0.0765 + final read", f"{cup15:.4f} (error {(cup15 - tgt15)*1000:+.2f} mg)")
    p("  if the 0.0765 g pre-dose reading was not powder in the cup", f"{cup15 - 0.0765:.4f} (error {(cup15 - 0.0765 - tgt15)*1000:+.1f} mg, "
      f"{(cup15 - 0.0765) / (37.2151 + cup15 - 0.0765) * 100:.2f} wt%)")
    p("  balance sum vs operator weighing before the last session", f"{(5.3120 - (42.5053 - 37.2151))*1000:+.1f} mg")
    p("composition 6.5676/(37.2151+6.5676)", f"{6.5676 / (37.2151 + 6.5676) * 100:.3f} wt%")

    print("\n== Container errors")
    for name, got, t in (("8 g charge", 8.0010, 8.0), ("7.5 wt% cup", 3.0432, 3.0407), ("15 wt% cup", 6.5676, 6.5674)):
        p(name, f"{(got - t)*1000:+.1f} mg = {(got - t) / t * 100:+.3f}%")

    print("\n== Executed settings of the bulk-only doses (Experimental 'Atomizer doses')")
    for k in ("56a01060", "a5fdadaa", "b13e5997", "f6a3403f", "cb3096e9", "d737cec5", "9480b818", "5851b6d6", "3e7490c2", "de4dd913"):
        log = serial(k)
        sets = dict(re.findall(r"^\[set\] (\w+) = (\S+)", log, re.M))
        p(k, ", ".join(f"{x}={sets.get(x)}" for x in ("bulk_only", "bulk_tilt_deg", "bulk_rpm", "bulk_taper_start_g",
                                                        "bulk_min_rpm", "bulk_boost_s", "tau_afterflow_s", "tap_cadence_off_ms", "bulk_poll_ms")))


if __name__ == "__main__":
    main()
