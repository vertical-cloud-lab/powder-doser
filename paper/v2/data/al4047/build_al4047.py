#!/usr/bin/env python3
"""Build the paper's Al 4047 tables from the raw dose records in data/opt/.

The SI's Al 4047 section (Tables tbl:al4047 and tbl:al4047charges) reports ten closed-loop doses of
Al 4047 powder into an 8 g atomizer charge (30 Sep 2026, PR #166) and two cups of byu-vcl PR #232's
composition spread (7.5 and 15 wt%, 19-20 Oct 2026, issue #186).  This script rebuilds those tables,
and the CSVs behind them, from the records:

  <records>/PROVENANCE.md                           folder -> source branch
  <records>/production-al4047-9fxeqt/zero/          the 8 g charge
  <records>/production-al4047-atomizer-cups/zero/   the two cups, with the hand-driven steps
  operator_inputs.csv (next to this script)         every value that no machine recorded

<records> is data/opt/ in this repository unless --records says otherwise.  From each folder the script
reads the executor's trial JSONs and raw serial logs (the aim, every `set` echo, the RESULT line, the
bulk polls), the raw logs of the agent's hand-driven sessions (serial_readback_*.log: every command and
scale read) and their step outputs (*.out).  It does not use the manual_trial_*.json documents, which
were rebuilt from the same logs on 21 Oct 2026 with hand-entered ledgers.

It writes, only after everything has been computed and checked,

  paper/v2/data/al4047/trials.csv             one row per closed-loop dose
  paper/v2/data/al4047/charges.csv            one row per container
  paper/v2/tables/table_al4047.tex            SI Table tbl:al4047 (the whole float)
  paper/v2/tables/table_al4047_charges.tex    SI Table tbl:al4047charges (the whole float)

and prints a report: the record (file:line) behind each number, the mass ledgers, the checks listed
in README.md, and every difference from the files it replaces and from the inline tables in si.tex.

    python3 paper/v2/data/al4047/build_al4047.py              # build and print the report
    python3 paper/v2/data/al4047/build_al4047.py --check      # compare with the files on disk only
    python3 paper/v2/data/al4047/build_al4047.py --records /path/to/data/opt --quiet

Standard library only; no network, no git.  Masses are decimals, never binary floats, and are
rounded half up.
"""

from __future__ import annotations

import argparse
import csv
import difflib
import io
import json
import re
import sys
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path
from statistics import median

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
SCRIPT = "paper/v2/data/al4047/build_al4047.py"
OPERATOR_INPUTS = HERE / "operator_inputs.csv"
OUT_TRIALS = HERE / "trials.csv"
OUT_CHARGES = HERE / "charges.csv"
OUT_TEX_TRIALS = REPO / "paper" / "v2" / "tables" / "table_al4047.tex"
OUT_TEX_CHARGES = REPO / "paper" / "v2" / "tables" / "table_al4047_charges.tex"
SI_TEX = REPO / "paper" / "si.tex"
MAIN_TEX = REPO / "paper" / "main.tex"

CHARGE8 = "production-al4047-9fxeqt"
CUPS = "production-al4047-atomizer-cups"
CUPS_README = f"data/opt/{CUPS}/README.md"

# rig_cmd.read_stable (data/opt/production-al4047-atomizer-cups/rig_cmd.py:48-62): a stable read is
# three consecutive ST reads within 0.3 mg; a US read starts the count again.
STABLE_N = 3
STABLE_TOL = Decimal("0.0003")

MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
NUMBER_WORDS = {2: "two", 3: "three", 4: "four", 5: "five", 6: "six", 7: "seven", 8: "eight",
                9: "nine", 10: "ten", 11: "eleven", 12: "twelve"}


@dataclass(frozen=True)
class Container:
    key: str
    folder: str
    label: str           # trials.csv 'charge'
    charge_label: str    # charges.csv 'charge'
    tex: str             # tbl:al4047 'Container'
    tex_charge: str      # tbl:al4047charges 'Container'
    readbacks: tuple     # logs of its hand-driven sessions and reads, in time order (README 'Files')


CONTAINERS = (
    Container("8g", CHARGE8, "8 g atomizer charge", "8 g atomizer charge (Al 4047 lot 9fxeqt)",
              "8~g charge", "8~g atomizer charge", ("serial_readback_20260930.log",)),
    Container("75wt", CUPS, "7.5 wt% cup", "7.5 wt% atomizer cup", r"7.5~wt\% cup", r"7.5~wt\% cup",
              ("serial_readback_20261019.log", "serial_readback_20261020.log",
               "serial_readback_20261020b.log")),
    Container("15wt", CUPS, "15 wt% cup", "15 wt% atomizer cup", r"15~wt\% cup", r"15~wt\% cup",
              ("serial_readback_20261020c.log", "serial_readback_20261020d.log")),
)

# delivered_g is the dose's RESULT final_g, except for these doses, where it is the balance read
# after the dose (as in the hand-assembled table of 4012927): 3e7490c2 has no RESULT line, and the
# other three are the readings their container's ledger counts (8 g charge: 3.4905 + 4.1906 +
# 0.3199 g; the 15 wt% cup's balance sum: 2.6723 + 2.2496 + 0.3901 g).  result_final_g and
# readback_g give both values for every dose.
DELIVERED_FROM_READBACK = ("3e7490c2", "de4dd913", "d737cec5", "9480b818")


@dataclass(frozen=True)
class BlockSpec:
    """A run of hand-driven sessions between closed-loop doses, on one dose's tare."""
    key: str
    container: str
    log: str
    first_session: str   # HH:MM:SS of the first and last '--- session' header in the block
    last_session: str
    start: str           # 'first-stable', or the uuid8 of the dose whose RESULT final_g it continues
    start_angle: int     # plate angle (deg) when the block began
    tex: str             # label in tbl:al4047charges
    phases: tuple = ()   # (label, first session, last session), README session table


BLOCKS = (
    # 20 Oct 02:33-02:49 UTC, over f6a3403f's tare.  It began 67 min after the dose, with a takeover
    # of the runner (booted at 0 deg, README.md:238), so it is measured from the stable read at the
    # takeover, as manual_trial_20261020b.json's hand_added_note says.
    BlockSpec("10-20b", "75wt", "serial_readback_20261020b.log", "02:33:59", "02:48:31",
              "first-stable", 0, "reverse and forward turns, stepwise dose",
              (("reverse turns at 0 deg", "02:34:35", "02:36:51"),
               ("A/B test of forward and reverse turns at 0 deg", "02:40:59", "02:40:59"),
               ("stepwise reverse dose", "02:45:38", "02:48:31"))),
    # 20 Oct 21:13-21:30 UTC, over cb3096e9's tare, straight after the dose (plate still at its 40 deg).
    # Measured from the dose's RESULT final_g, as manual_trial_20261020c.json's note says, so it
    # includes what fell while the plate was at 40 deg and was eased to 0 deg.
    BlockSpec("10-20c", "15wt", "serial_readback_20261020c.log", "21:13:25", "21:29:13",
              "cb3096e9", 40, "reverse and forward turns, rocking"),
    # 20 Oct 22:17-22:21 UTC, over 5851b6d6's tare: the top-up at the dose's 40 deg, then the plate
    # eased to 0 deg.  Measured from the dose's RESULT final_g (manual_trial_20261020d.json).
    BlockSpec("10-20d", "15wt", "serial_readback_20261020d.log", "22:17:25", "22:21:02",
              "5851b6d6", 40, "top-up"),
)
# The step output that each hand-driven script printed (its STABLE lines must match the raw log).
STEP_OUTPUTS = {"serial_readback_20261020b.log": ("02:45:38", "dose_rev_20261020b.out"),
                "serial_readback_20261020c.log": ("21:18:06", "unclog_dose_20261020c.out"),
                "serial_readback_20261020d.log": ("22:17:25", "topup_20261020d.out")}

KINDS = ("operator weighing", "computed elsewhere", "reconstructed", "other")


# --------------------------------------------------------------------------- numbers

def dec(x) -> Decimal:
    if isinstance(x, Decimal):
        return x
    if isinstance(x, (int, str)) and not isinstance(x, bool):
        return Decimal(x)
    raise TypeError(f"expected a decimal, got {x!r}")


def rnd(x, places: int) -> Decimal:
    r = dec(x).quantize(Decimal(1).scaleb(-places), rounding=ROUND_HALF_UP)
    return abs(r) if r == 0 else r


def fmt(x, places: int) -> str:
    return str(rnd(x, places))


def sfmt(x, places: int) -> str:
    s = fmt(x, places)
    return s if s.startswith("-") else "+" + s


def compact(x) -> str:
    """40.0 -> '40', 3.50 -> '3.5'."""
    return format(dec(x).normalize(), "f")


def fmt_err(x_mg) -> str:
    """Error vs aim in mg: two decimals, one trailing zero dropped (0.95, -318.9)."""
    s = fmt(x_mg, 2)
    return s[:-1] if s.endswith("0") else s


def hms(ts: datetime) -> str:
    return ts.strftime("%H:%M:%S")


class BuildError(SystemExit):
    pass


def check(cond: bool, msg: str) -> None:
    if not cond:
        raise BuildError(f"check failed: {msg}")


# --------------------------------------------------------------------------- records

class Records:
    def __init__(self, root: Path):
        self.root = root
        self._lines: dict[Path, list[str]] = {}

    def path(self, folder: str, name: str) -> Path:
        p = self.root / folder / "zero" / name
        if not p.is_file():
            raise BuildError(f"missing record: {p}")
        return p

    def lines(self, p: Path) -> list[str]:
        if p not in self._lines:
            self._lines[p] = p.read_text(encoding="utf-8").splitlines()
        return self._lines[p]

    def rel(self, p: Path) -> str:
        return "data/opt/" + p.relative_to(self.root).as_posix()

    def ref(self, p: Path, a: int, b: int | None = None) -> str:
        return f"{self.rel(p)}:{a}" + (f"-{b}" if b is not None and b != a else "")


def short(ref: str) -> str:
    """data/opt/<folder>/zero/<file>:<line> -> <file>:<line>."""
    return ref.rsplit("/", 1)[-1]


def read_provenance(root: Path) -> dict[str, tuple[str, str]]:
    p = root / "PROVENANCE.md"
    if not p.is_file():
        raise BuildError(f"missing {p}")
    out = {}
    row = re.compile(r"^\|\s*`([^`/]+)/`\s*\|.*\|\s*`([^`]+)`\s*\|\s*`([0-9a-f]{7,40})`\s*\|\s*$")
    for line in p.read_text(encoding="utf-8").splitlines():
        m = row.match(line)
        if m:
            out[m.group(1)] = (m.group(2), m.group(3))
    for folder in (CHARGE8, CUPS):
        check(folder in out, f"PROVENANCE.md lists {folder}/")
    return out


@dataclass
class Input:
    key: str
    value: Decimal | None
    unit: str
    what: str
    kind: str
    source: str
    line: int


def read_operator_inputs(path: Path) -> dict[str, Input]:
    text = path.read_text(encoding="utf-8")
    reader = csv.DictReader(io.StringIO(text, newline=""))
    check(reader.fieldnames == ["key", "value", "unit", "what", "kind", "source"],
          f"{path.name} columns are key,value,unit,what,kind,source")
    out: dict[str, Input] = {}
    for row in reader:
        check(row["kind"] in KINDS, f"{path.name}: {row['key']}: kind {row['kind']!r} is one of {KINDS}")
        check(row["key"] not in out, f"{path.name}: {row['key']} appears once")
        check(bool(row["source"].strip()), f"{path.name}: {row['key']} has a source")
        out[row["key"]] = Input(row["key"], Decimal(row["value"]) if row["value"].strip() else None,
                                row["unit"], row["what"], row["kind"], row["source"],
                                reader.line_num)
    for key in ("cup75_cup_g", "cup75_plug_g", "cup75_leak_g", "cup75_target_wt_frac",
                "cup15_cup_plug_g", "cup15_weighed_g", "cup15_target_wt_frac",
                "cup15_prezero_is_powder", "cup15_check_weighing_g", "cup75_check_weighing_g"):
        check(key in out, f"{path.name} has {key}")
    check(out["cup15_prezero_is_powder"].value in (0, 1), "cup15_prezero_is_powder is 0 or 1")
    return out


# --------------------------------------------------------------------------- hand-driven session logs

HEADER = re.compile(r"^--- (\S+)(?: (.*?))? ---$")
STAMP = re.compile(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(?:\.\d+)?\+00:00")
SCALE = re.compile(r"^\[scale\] (ST|US) (-?\d+(?:\.\d+)?) g$")


@dataclass
class Segment:
    path: Path
    kind: str            # session, rig_cmd, readback, handback, unclog_dose, topup
    header: str
    line: int
    ts: datetime | None  # its own stamp, or that of the session it belongs to
    items: list = field(default_factory=list)
    # items: ('cmd', line, text) | ('read', line, flag, g, single) | ('stable', line, g)

    def reads(self):
        return [it for it in self.items if it[0] == "read"]

    def stables(self):
        return [it for it in self.items if it[0] == "stable"]


def parse_session_log(recs: Records, path: Path) -> list[Segment]:
    """Split a raw session log at its '--- ... ---' headers and find rig_cmd's stable reads.

    A stable read is what rig_cmd.read_stable returned: three consecutive ST reads within 0.3 mg,
    the value being the third.  Every command other than 'w' starts the count again.  The one read
    taken straight after an 'r' command (rig_cmd's rot<deg>, or a step of the stepwise scripts), or
    after the 't' commands of rig_cmd's tap<n>, is read_scale rather than read_stable: it is marked
    single and not counted.  (The stepwise scripts' own tap bursts are not followed by a read.)
    The STABLE lines of the step outputs check all this (STEP_OUTPUTS)."""
    segs: list[Segment] = []
    session_ts = None
    cur = None
    hist: list[Decimal] = []
    single_next = tap_reads = False
    for n, line in enumerate(recs.lines(path), 1):
        m = HEADER.match(line)
        if m:
            kind, rest = m.group(1), m.group(2) or ""
            stamp = STAMP.search(rest)
            ts = datetime.fromisoformat(stamp.group(0)) if stamp else None
            if kind == "session":
                session_ts = ts
            cur = Segment(path, kind, rest, n, ts or session_ts)
            segs.append(cur)
            hist, single_next = [], False
            tap_reads = kind == "rig_cmd" and bool(re.search(r"(?:^| )tap\d*(?: |$)", rest))
            continue
        if cur is None:
            continue
        if line == ">>" or line.startswith(">> "):
            text = line[3:].strip()
            cur.items.append(("cmd", n, text))
            if text != "w":
                hist = []
                single_next = text.startswith("r ") or (text == "t" and tap_reads)
            continue
        m = SCALE.match(line)
        if not m:
            continue
        flag, g = m.group(1), Decimal(m.group(2))
        cur.items.append(("read", n, flag, g, single_next))
        if single_next:
            single_next, hist = False, []
            continue
        if flag != "ST":
            hist = []
            continue
        hist.append(g)
        if len(hist) >= STABLE_N and max(hist[-STABLE_N:]) - min(hist[-STABLE_N:]) <= STABLE_TOL:
            cur.items.append(("stable", n, g))
            hist = []
    check(all(s.ts is not None for s in segs), f"every segment of {path.name} has a time")
    return segs


STEP = re.compile(r"^DOSE step (\d+) ([+-]\d+(?:\.\d+)?) deg: (\d+\.\d+) -> (\d+\.\d+) g "
                  r"\(([+-]\d+(?:\.\d+)?) mg\)(?: (\d\d:\d\d:\d\d))?$")


@dataclass
class StepOutput:
    path: Path
    stables: list    # (line, g)
    steps: list      # (line, index, deg, g0, g1, added_mg)
    tail: list       # (line, text) of DOSE done / DOSE over target / FINAL lines


def parse_step_output(recs: Records, path: Path) -> StepOutput:
    out = StepOutput(path, [], [], [])
    for n, line in enumerate(recs.lines(path), 1):
        if line.startswith("STABLE "):
            out.stables.append((n, Decimal(line.split()[1])))
        elif (m := STEP.match(line)):
            out.steps.append((n, int(m.group(1)), Decimal(m.group(2)), Decimal(m.group(3)),
                              Decimal(m.group(4)), Decimal(m.group(5))))
        elif line.startswith(("DOSE done", "DOSE over", "DOSE abort", "FINAL")):
            out.tail.append((n, line))
    return out


# --------------------------------------------------------------------------- executor trials

SET = re.compile(r"^\[set\] (\w+) = (\S+) \(was .*\)$")
AIM = re.compile(r"^>> g (\d+\.\d+)\s*$")
TARED = re.compile(r"^\[dose\] tared: baseline ([+-]\d+(?:\.\d+)?) mg")
POLL = re.compile(r"^\[phase 1 bulk(?:-only)?\] poll (\d+)(?: \([^)]*\))?: mass (-?\d+\.\d+) / "
                  r".*elapsed (\d+(?:\.\d+)?) s")
SETTING_KEYS = ("bulk_tilt_deg", "trickle_tilt_deg", "tap_tilt_deg", "bulk_rpm", "tap_cadence_on_ms",
                "tap_cadence_off_ms", "bulk_taper_start_g", "bulk_min_rpm", "bulk_boost_s",
                "bulk_max_passes", "tau_afterflow_s")


@dataclass
class Trial:
    uuid: str
    folder: str
    json_path: Path
    log_path: Path
    doc: dict
    started: datetime
    ended: datetime
    aim: Decimal
    aim_line: int
    sets: dict              # key -> (value text, line)
    baseline: Decimal
    baseline_ref: str
    result: dict | None
    result_line: int | None
    polls: list             # (line, elapsed s, mass g)
    memerr_line: int | None
    container: Container | None = None
    readback: Decimal | None = None
    readback_src: str = ""
    readback_ref: str = ""
    delivered: Decimal | None = None
    delivered_src: str = ""
    delivered_ref: str = ""

    @property
    def u8(self) -> str:
        return self.uuid[:8]

    def setting(self, key: str) -> str | None:
        return self.sets[key][0] if key in self.sets else None

    def num(self, key: str) -> Decimal:
        check(key in self.sets, f"{self.u8}: the serial log sets {key}")
        return Decimal(self.sets[key][0])

    @property
    def bulk_only(self) -> bool:
        return self.setting("bulk_only") == "True"

    @property
    def status(self) -> str:
        return self.doc["flags"]["status"]

    def result_ref(self, recs: Records) -> str:
        return recs.ref(self.log_path, self.result_line)

    def series(self) -> list[tuple[Decimal, Decimal]]:
        """(s since the dose started, g over its tare) through the bulk phase: the telemetry rows,
        or the serial log's bulk polls where the telemetry was cut short (30 Sep doses)."""
        tel = self.doc.get("telemetry") or {}
        truncated = not self.result or self.result.get("telemetry_truncated")
        if tel.get("rows") and not truncated:
            head = tel["header"].split(",")
            it, im = head.index("t_s"), head.index("m_g")
            rows = [r.split(",") for r in tel["rows"]]
            return [(Decimal(r[it]), Decimal(r[im])) for r in rows if r[1] == "bulk" and r[im]]
        return [(t, g) for _, t, g in self.polls]


def load_trial(recs: Records, folder: str, json_path: Path) -> Trial:
    doc = json.loads(json_path.read_text(encoding="utf-8"), parse_float=Decimal)
    uuid = doc["trial_uuid"]
    log = recs.path(folder, f"serial_{uuid}.log")
    sets: dict = {}
    aim = aim_line = tared = tared_line = result = result_line = memerr = None
    polls: list = []
    for n, line in enumerate(recs.lines(log), 1):
        if aim is None:
            if (m := SET.match(line)):
                sets[m.group(1)] = (m.group(2), n)
            elif (m := AIM.match(line)):
                aim, aim_line = Decimal(m.group(1)), n
            continue
        check(not AIM.match(line), f"{uuid[:8]}: one '>> g' line")
        if tared is None and (m := TARED.match(line)):
            tared, tared_line = Decimal(m.group(1)) / 1000, n
        elif (m := POLL.match(line)):
            polls.append((n, Decimal(m.group(3)), Decimal(m.group(2))))
        elif line.startswith("RESULT "):
            check(result is None, f"{uuid[:8]}: one RESULT line")
            result, result_line = json.loads(line[len("RESULT "):], parse_float=Decimal), n
        elif memerr is None and "MemoryError" in line:
            memerr = n
    check(aim is not None and tared is not None, f"{uuid[:8]}: aim and tare lines in the serial log")
    check(aim == dec(doc["target_g"]), f"{uuid[:8]}: '>> g' aim equals the JSON target_g")
    if result is not None:
        baseline, baseline_ref = dec(result["baseline_g"]), recs.ref(log, result_line)
        check(abs(baseline * 1000 - tared * 1000) <= Decimal("0.05"),
              f"{uuid[:8]}: RESULT baseline_g agrees with the tared line")
        check(result["status"] == doc["flags"]["status"], f"{uuid[:8]}: RESULT status = flags.status")
        check(dec(result["final_g"]) == dec(doc["outcomes"]["settled_final_g"]) or
              rnd(result["final_g"], 4) == rnd(doc["outcomes"]["settled_final_g"], 4),
              f"{uuid[:8]}: RESULT final_g = outcomes.settled_final_g")
    else:
        baseline, baseline_ref = tared, recs.ref(log, tared_line)
    pe = doc.get("parameters_executed") or {}
    for key in SETTING_KEYS:
        if key in pe and key in sets:
            check(Decimal(sets[key][0]) == dec(pe[key]),
                  f"{uuid[:8]}: [set] {key} = parameters_executed.{key}")
    return Trial(uuid, folder, json_path, log, doc, datetime.fromisoformat(doc["started_utc"]),
                 datetime.fromisoformat(doc["ended_utc"]), aim, aim_line, sets, baseline,
                 baseline_ref, result, result_line, polls, memerr)


def window_rates(series, window_s) -> list[tuple[Decimal, Decimal, Decimal]]:
    """Feed rate (mg/s) over trailing windows sampled once per window from the first point, as
    plot_15wt.py's rate() does: (window start s, window end s, mg/s)."""
    out, j = [], 0
    for i, (t, g) in enumerate(series):
        if t - series[j][0] >= window_s:
            out.append((series[j][0], t, (g - series[j][1]) * 1000 / (t - series[j][0])))
            j = i
    return out


def mass_at(series, t_max) -> tuple[Decimal, Decimal]:
    """The last (t, g) at or before t_max."""
    pts = [p for p in series if p[0] <= t_max]
    return pts[-1]


# --------------------------------------------------------------------------- blocks of hand-driven steps

@dataclass
class Interval:
    """From one stable read (or a block's start) to the next, with the commands in between."""
    seg: Segment
    line: int
    g0: Decimal
    g1: Decimal
    fwd_deg: Decimal
    rev_deg: Decimal
    taps: int
    angles: tuple
    plate_moves: int

    @property
    def gain(self) -> Decimal:
        return self.g1 - self.g0

    @property
    def category(self) -> str:
        if not self.fwd_deg and not self.rev_deg:
            return "auger stopped"
        check(len(set(self.angles)) == 1, "the plate did not move during a run of auger turns")
        kind = "rocking" if self.fwd_deg and self.rev_deg else ("reverse" if self.rev_deg else "forward")
        return f"{kind} at {compact(self.angles[0])} deg"


@dataclass
class Block:
    spec: BlockSpec
    segs: list
    start_g: Decimal
    start_ref: str
    intervals: list
    end_g: Decimal
    end_ref: str
    phases: list          # (label, gain, end g, end ref, intervals)

    @property
    def gain(self) -> Decimal:
        return self.end_g - self.start_g

    def categories(self) -> dict[str, Decimal]:
        out: dict[str, Decimal] = {}
        for iv in self.intervals:
            out[iv.category] = out.get(iv.category, Decimal(0)) + iv.gain
        return out


def walk(segs, g0: Decimal, angle) -> list[Interval]:
    out = []
    fwd = rev = Decimal(0)
    taps = moves = 0
    angles: list = []
    for seg in segs:
        for it in seg.items:
            if it[0] == "cmd":
                text = it[2]
                if text.startswith("a "):
                    angle, moves = Decimal(text[2:]), moves + 1
                elif text.startswith("r "):
                    deg = Decimal(text[2:])
                    fwd, rev = (fwd + deg, rev) if deg > 0 else (fwd, rev - deg)
                    angles.append(angle)
                elif text == "t":
                    taps += 1
            elif it[0] == "stable":
                out.append(Interval(seg, it[1], g0, it[2], fwd, rev, taps, tuple(angles), moves))
                g0 = it[2]
                fwd = rev = Decimal(0)
                taps = moves = 0
                angles = []
    return out


def session_hms(seg: Segment) -> str:
    return hms(seg.ts)


def build_block(recs: Records, spec: BlockSpec, logs: dict, trials: dict) -> Block:
    path = recs.path(CUPS, spec.log)
    segs = [s for s in logs[spec.log] if spec.first_session <= session_hms(s) <= spec.last_session]
    check(bool(segs), f"block {spec.key}: sessions found")
    if spec.start == "first-stable":
        first = next(it for s in segs for it in s.stables())
        start_g, start_ref = first[2], recs.ref(path, first[1])
        intervals = walk(segs, start_g, spec.start_angle)[1:]
    else:
        t = trials[spec.start]
        start_g, start_ref = dec(t.result["final_g"]), t.result_ref(recs)
        check(spec.start_angle == t.num("bulk_tilt_deg"), f"block {spec.key} starts at the dose's tilt")
        intervals = walk(segs, start_g, spec.start_angle)
    end = intervals[-1]
    phases = []
    for label, s0, s1 in spec.phases:
        ivs = [iv for iv in intervals if s0 <= session_hms(iv.seg) <= s1]
        phases.append((label, sum((iv.gain for iv in ivs), Decimal(0)), ivs[-1].g1,
                       recs.ref(path, ivs[-1].line), ivs))
    if phases:
        check(sum(p[1] for p in phases) == end.g1 - start_g, f"block {spec.key}: phases add up")
        check(sum(len(p[4]) for p in phases) == len(intervals), f"block {spec.key}: phases cover it")
    return Block(spec, segs, start_g, start_ref, intervals, end.g1, recs.ref(path, end.line), phases)


def runs(intervals) -> list[dict]:
    """Merge consecutive intervals of one category within one session segment."""
    out: list[dict] = []
    for iv in intervals:
        key = (iv.seg.line, iv.category)
        if out and out[-1]["key"] == key:
            r = out[-1]
            r.update(g1=iv.g1, line=iv.line, fwd=r["fwd"] + iv.fwd_deg, rev=r["rev"] + iv.rev_deg,
                     taps=r["taps"] + iv.taps, n=r["n"] + 1)
        else:
            out.append(dict(key=key, seg=iv.seg, cat=iv.category, g0=iv.g0, g1=iv.g1, line=iv.line,
                            fwd=iv.fwd_deg, rev=iv.rev_deg, taps=iv.taps, n=1))
    return out


# --------------------------------------------------------------------------- the build

@dataclass
class Term:
    label: str
    value: Decimal
    ref: str
    covers: tuple = ()       # uuid8s and block keys whose mass this reading includes
    operator: bool = False   # an operator input rather than a balance reading
    unconfirmed: bool = False


@dataclass
class Build:
    report: list
    outputs: dict            # Path -> text
    trials: list
    charges: list


class Reporter(list):
    def __call__(self, line: str = "") -> None:
        self.append(line)


def first_reads_after(logs, names, t) -> Segment | None:
    for name in names:
        for seg in logs[name]:
            if seg.ts > t and seg.reads():
                return seg
    return None


def last_stable_between(recs, logs, names, t0, t1) -> tuple[Decimal, str]:
    """The last stable read in the sessions that began after t0 (and before t1)."""
    hits = [(seg.path, it) for name in names for seg in logs[name]
            if seg.ts > t0 and (t1 is None or seg.ts < t1) for it in seg.stables()]
    check(bool(hits), f"a stable read between {t0} and {t1}")
    path, it = hits[-1]
    return it[2], recs.ref(path, it[1])


def build(records_root: Path) -> Build:
    R = Reporter()
    recs = Records(records_root)
    prov = read_provenance(records_root)
    op = read_operator_inputs(OPERATOR_INPUTS)
    R(f"Al 4047 tables from {records_root}")
    R("")
    R("== Operator inputs (operator_inputs.csv: the values no machine recorded)")
    for i in op.values():
        val = compact(i.value) if i.value is not None else "(blank: not recorded)"
        R(f"  {i.key} = {val} {i.unit} [{i.kind}] line {i.line}")
        R(f"      {i.source}")

    # ---- targets, from the operator inputs
    w75, w15 = op["cup75_target_wt_frac"].value, op["cup15_target_wt_frac"].value
    cup_plug75 = op["cup75_cup_g"].value + op["cup75_plug_g"].value
    cup_plug15 = op["cup15_cup_plug_g"].value
    targets = {"75wt": w75 / (1 - w75) * cup_plug75, "15wt": w15 / (1 - w15) * cup_plug15}

    # ---- trials
    trials: list[Trial] = []
    for folder in (CHARGE8, CUPS):
        for p in sorted((records_root / folder / "zero").glob("trial_*.json")):
            trials.append(load_trial(recs, folder, p))
    trials.sort(key=lambda t: t.started)
    by_u8 = {t.u8: t for t in trials}
    check(len(by_u8) == len(trials), "uuid8s are unique")
    conts = {c.key: c for c in CONTAINERS}
    for t in trials:
        if t.folder == CHARGE8:
            t.container = conts["8g"]
        else:
            goal = dec(t.doc["covariates"]["total_powder_target_g"])
            keys = [k for k in ("75wt", "15wt") if rnd(targets[k], 4) == rnd(goal, 4)]
            check(len(keys) == 1, f"{t.u8}: covariates.total_powder_target_g {goal} matches one cup's "
                                  f"target from operator_inputs.csv")
            t.container = conts[keys[0]]

    # cross-check the operator inputs against what the agent copied into the trial records
    cov = {t.u8: t.doc.get("covariates") or {} for t in trials}
    for u8, key, inp in (("a5fdadaa", "cup_mass_g", "cup75_cup_g"),
                         ("a5fdadaa", "plug_mass_g_assumed", "cup75_plug_g"),
                         ("a5fdadaa", "already_in_cup_g", "cup75_leak_g"),
                         ("cb3096e9", "cup_plus_plug_mass_g", "cup15_cup_plug_g"),
                         ("5851b6d6", "cup_plug_powder_weighed_g", "cup15_weighed_g")):
        check(dec(cov[u8][key]) == op[inp].value, f"{inp} = trial {u8} covariates.{key}")
    check(compact(op["cup15_weighed_g"].value) + "g" in cov["5851b6d6"]["requested_by"].replace(" ", ""),
          "5851b6d6's requested_by quotes the operator's 42.5053 g")

    # ---- session logs
    logs = {name: parse_session_log(recs, recs.path(c.folder, name))
            for c in CONTAINERS for name in c.readbacks}
    R("")
    R("== Stable reads checked against the step outputs (rig_cmd.read_stable's STABLE lines)")
    for name, (session, out_name) in STEP_OUTPUTS.items():
        out = parse_step_output(recs, recs.path(CUPS, out_name))
        seg_st = [it[2] for seg in logs[name] if session_hms(seg) == session for it in seg.stables()]
        check(seg_st == [g for _, g in out.stables],
              f"{out_name}'s {len(out.stables)} STABLE lines = the stable reads found in {name} {session}")
        R(f"  {out_name}: {len(out.stables)} STABLE lines = {name} session {session}")
    starts = [min(t.started for t in trials if t.container is c) for c in CONTAINERS]
    for k, c in enumerate(CONTAINERS):
        lo = starts[k] - timedelta(hours=1)
        hi = starts[k + 1] if k + 1 < len(starts) else None
        for name in c.readbacks:
            check(all(lo <= s.ts and (hi is None or s.ts < hi) for s in logs[name]),
                  f"{name}'s sessions fall between {c.key}'s first dose and the next container's")

    # ---- readbacks and delivered masses
    for t in trials:
        # readback: the first session with scale reads after the dose.  rig_cmd's sessions give
        # its first stable read; the executor's readback of 30 Sep took plain reads with no three
        # agreeing ST reads, so there it is their median (the README's figures).  Less the dose's
        # software baseline, which is zero for the cups.
        seg = first_reads_after(logs, t.container.readbacks, t.ended)
        if seg is not None and seg.stables():
            it = seg.stables()[0]
            t.readback, t.readback_ref = it[2] - t.baseline, recs.ref(seg.path, it[1])
            t.readback_src = f"first stable read after the dose ({t.readback_ref})"
            check(t.baseline == 0, f"{t.u8}: a rig_cmd readback is on a zero baseline")
        elif seg is not None:
            check(t.folder == CHARGE8, f"{t.u8}: only the 30 Sep readbacks lack a stable read")
            vals, lines = [r[3] for r in seg.reads()], [r[1] for r in seg.reads()]
            t.readback, t.readback_ref = median(vals) - t.baseline, recs.ref(seg.path, lines[0], lines[-1])
            t.readback_src = (f"median of the {len(vals)} reads after the dose ({t.readback_ref}) less "
                              f"its {compact(t.baseline * 1000)} mg baseline ({t.baseline_ref})")
        if t.u8 in DELIVERED_FROM_READBACK:
            check(t.readback is not None, f"{t.u8} has a readback")
            t.delivered, t.delivered_src, t.delivered_ref = t.readback, t.readback_src, t.readback_ref
        else:
            t.delivered, t.delivered_ref = dec(t.result["final_g"]), t.result_ref(recs)
            t.delivered_src = f"RESULT final_g ({t.delivered_ref})"
    check(all(t.delivered is not None for t in trials), "every dose has a delivered mass")

    # ---- hand-driven blocks
    blocks = {spec.key: build_block(recs, spec, logs, by_u8) for spec in BLOCKS}

    # ---- container ledgers
    def dose(u8):
        return by_u8[u8]

    def tr(c):
        return [t for t in trials if t.container.key == c]

    t8, t75, t15 = tr("8g"), tr("75wt"), tr("15wt")
    check([t.u8 for t in t75] == ["a5fdadaa", "b13e5997", "f6a3403f"], "7.5 wt% cup doses")
    check([t.u8 for t in t15] == ["cb3096e9", "d737cec5", "9480b818", "5851b6d6"], "15 wt% cup doses")
    names75, names15 = conts["75wt"].readbacks, conts["15wt"].readbacks
    target8 = t8[0].aim
    for t in t8[1:]:
        check(dec(cov[t.u8]["total_target_g"]) == target8, f"{t.u8} covariates.total_target_g = first aim")
    targets["8g"] = target8

    a5, b1, f6 = t75
    cb, d7, n9, s5 = t15
    v, r = last_stable_between(recs, logs, names75, a5.started, b1.started)
    l75 = [Term("leaked in when the auger was fitted (operator)", op["cup75_leak_g"].value,
                f"operator_inputs.csv:{op['cup75_leak_g'].line}", (), operator=True),
           Term("a5fdadaa, last stable read over its tare", v, r, ("a5fdadaa",))]
    v, r = last_stable_between(recs, logs, names75, b1.started, f6.started)
    l75.append(Term("b13e5997, last stable read over its tare", v, r, ("b13e5997",)))
    v, r = last_stable_between(recs, logs, names75, f6.started, None)
    check((v, r) == (blocks["10-20b"].end_g, blocks["10-20b"].end_ref), "7.5 wt% cup's last read ends 10-20b")
    l75.append(Term("f6a3403f and the hand-driven steps of 20 Oct 02:33-02:49, over f6a3403f's tare",
                    v, r, ("f6a3403f", "10-20b")))

    weighed = op["cup15_weighed_g"].value - op["cup15_cup_plug_g"].value
    prezero, prezero_ref = last_stable_between(recs, logs, names15, n9.ended, s5.started)
    v, r = last_stable_between(recs, logs, names15, s5.started, None)
    check((v, r) == (blocks["10-20d"].end_g, blocks["10-20d"].end_ref), "15 wt% cup's last read ends 10-20d")
    l15 = [Term("weighed by the operator: cup, plug and powder less cup and plug", weighed,
                f"operator_inputs.csv:{op['cup15_weighed_g'].line} and :{op['cup15_cup_plug_g'].line}",
                ("cb3096e9", "d737cec5", "9480b818", "10-20c"), operator=True),
           Term("on the balance before 5851b6d6, over the operator's zero", prezero, prezero_ref, (),
                unconfirmed=True),
           Term("5851b6d6 and the top-up, over 5851b6d6's tare", v, r, ("5851b6d6", "10-20d"))]
    l8 = [Term(f"{t.u8}, over its tare", t.delivered, t.delivered_ref, (t.u8,)) for t in t8]
    balance15 = blocks["10-20c"].end_g + d7.delivered + n9.delivered
    count_prezero = op["cup15_prezero_is_powder"].value == 1
    cup_plugs = {"8g": None, "75wt": cup_plug75, "15wt": cup_plug15}

    charges = []
    for c, ledger, doses in ((conts["8g"], l8, t8), (conts["75wt"], l75, t75), (conts["15wt"], l15, t15)):
        counted = [x for x in ledger if count_prezero or not x.unconfirmed]
        total = sum((x.value for x in counted), Decimal(0))
        unconf = sum((x.value for x in ledger if x.unconfirmed), Decimal(0))
        closed = sum((t.delivered for t in doses), Decimal(0))
        hand = sum((b.gain for b in blocks.values() if b.spec.container == c.key), Decimal(0))
        residuals = []
        for x in counted:
            covered = sum((by_u8[k].delivered for k in x.covers if k in by_u8), Decimal(0)) + \
                sum((blocks[k].gain for k in x.covers if k in blocks), Decimal(0))
            if x.value - covered:
                residuals.append((x, x.value - covered))
        other = total - closed - hand
        check(other == sum((d for _, d in residuals), Decimal(0)), f"{c.key}: residuals add up")
        charges.append(dict(c=c, ledger=ledger, total=total, unconf=unconf, closed=closed, hand=hand,
                            other=other, residuals=residuals, doses=doses, target=targets[c.key],
                            cup_plug=cup_plugs[c.key],
                            blocks=[b for b in blocks.values() if b.spec.container == c.key]))
    ch = {x["c"].key: x for x in charges}

    # ---- audit numbers
    # de4dd913: bulk rate, and what the trickle and tap phases added
    de = dose("de4dd913")
    ev = de.result["stop_events"]
    check([e["phase"] for e in ev] == ["bulk", "trickle"], "de4dd913 stop events are bulk, trickle")
    bulk_settled, trickle_settled = dec(ev[0]["settled_g"]), dec(ev[1]["settled_g"])
    de_trickle, de_tap = trickle_settled - bulk_settled, dec(de.result["final_g"]) - trickle_settled
    de_avg = bulk_settled * 1000 / dec(de.result["t_bulk_s"])
    de_w = {w: window_rates(de.series(), Decimal(w)) for w in (20, 30, 60, 120)}
    # 3e7490c2: when the MemoryError struck
    e3 = dose("3e7490c2")
    check(e3.result is None and e3.memerr_line is not None, "3e7490c2 ended with a MemoryError, no RESULT")
    e3_last, e3_first = e3.polls[-1], e3.polls[0]
    check(e3_last[0] < e3.memerr_line, "3e7490c2's last poll precedes the MemoryError")
    e3_in_bulk = e3_last[1] - e3_first[1]
    # a5fdadaa: the first 6 s, then the rate to the end
    a_ser = a5.series()
    a_t0 = a_ser[0][0]
    a_t6, a_m6 = mass_at(a_ser, a_t0 + 6)
    a_after = (a_ser[-1][1] - a_m6) * 1000 / (a_ser[-1][0] - a_t6)
    # 15 wt% cup's three stalling doses: first-window rates, and when each fell to 2 mg/s
    first10 = {t.u8: window_rates(t.series(), Decimal(10))[0][2] for t in (cb, d7, n9)}
    first20 = {t.u8: (mass_at(t.series(), t.series()[0][0] + 20)[1] - t.series()[0][1]) * 1000 / 20
               for t in (cb, d7, n9)}
    fell = {}
    for t in (cb, d7, n9):
        w = window_rates(t.series(), Decimal(30))
        low = next((x for x in w if x[2] <= 2), None)
        fell[t.u8] = (low[0] - t.series()[0][0], low[1] - t.series()[0][0], low[2]) if low else None
    # 5851b6d6's rate
    s5_avg = dec(s5.result["final_g"]) * 1000 / dec(s5.result["t_total_s"])
    s5_bulk = dec(s5.result["final_g"]) * 1000 / dec(s5.result["t_bulk_s"])
    check(s5_avg <= 25 <= s5_bulk, "'about 25 mg/s' lies between 5851b6d6's dose and bulk averages")
    # 10-20b: the reverse turns until the outlet freed
    b20 = blocks["10-20b"]
    unclog_ivs = b20.phases[0][4]
    rev_before = rev_total = Decimal(0)
    freed = None
    last_g, last_ref = b20.start_g, b20.start_ref
    pending = None
    for seg in [s for s in b20.segs if b20.spec.phases[0][1] <= session_hms(s) <= b20.spec.phases[0][2]]:
        for it in seg.items:
            if it[0] == "cmd" and it[2].startswith("r "):
                pending = Decimal(it[2][2:])
            elif it[0] == "read":
                if pending is not None and it[4]:
                    check(pending < 0, "the unclog turns were all reverse")
                    if freed is None and it[3] - last_g > Decimal("0.010"):
                        freed = dict(turns_before=rev_total / 360, g_before=last_g, ref_before=last_ref,
                                     g=it[3], ref=recs.ref(seg.path, it[1]))
                    rev_total -= pending
                    pending = None
                last_g, last_ref = it[3], recs.ref(seg.path, it[1])
    check(freed is not None, "the outlet freed during the reverse turns of 20 Oct")
    unclog_end = b20.phases[0][2]
    after_turns = rev_total / 360 - freed["turns_before"]
    after_gain = unclog_end - freed["g_before"]
    check(sum(iv.fwd_deg for iv in unclog_ivs) == 0, "no forward turns before the outlet freed")
    # 10-20b: the A/B test and the stepwise dose
    ab = []
    for iv in b20.phases[1][4]:
        turns = (iv.fwd_deg + iv.rev_deg) / 360
        if not turns:
            label = "taps only" if iv.taps else "no command (between sessions)"
        else:
            label = ("forward" if iv.fwd_deg else "reverse") + (
                ", one tap burst per half turn" if iv.taps else ", no taps")
        ab.append((label, turns, iv.gain, iv.gain * 1000 / turns if turns else None,
                   recs.ref(iv.seg.path, iv.line)))
    rev_out = parse_step_output(recs, recs.path(CUPS, "dose_rev_20261020b.out"))
    halves = [s[5] for s in rev_out.steps if abs(s[2]) == 180]
    smaller = [s for s in rev_out.steps if abs(s[2]) != 180]
    stepwise_own = rev_out.steps[-1][4] - rev_out.steps[0][3]
    # 10-20c: the second stall
    b20c = blocks["10-20c"]
    unc_out = parse_step_output(recs, recs.path(CUPS, "unclog_dose_20261020c.out"))
    unc_deg = sum((abs(s[2]) for s in unc_out.steps), Decimal(0))
    unc_gain = unc_out.steps[-1][4] - unc_out.steps[0][3]
    unc_steps = [s[5] for s in unc_out.steps]
    cats = b20c.categories()
    rev0_20c = cats.get("reverse at 0 deg", Decimal(0))
    rev_turns_0_20c = sum((iv.rev_deg for iv in b20c.intervals if iv.angles and iv.angles[0] == 0),
                          Decimal(0)) / 360
    top_out = parse_step_output(recs, recs.path(CUPS, "topup_20261020d.out"))
    top_steps_gain = top_out.steps[-1][4] - top_out.steps[0][3]

    # ---- rows of trials.csv
    branch = {f: prov[f][0] for f in prov}
    first_bulk_only = next(t.u8 for t in trials if t.bulk_only)
    trial_rows, tex_rows = [], []
    for t in trials:
        tilt, rpm = t.num("bulk_tilt_deg"), t.num("bulk_rpm")
        on, off = t.num("tap_cadence_on_ms"), t.num("tap_cadence_off_ms")
        commanded = Decimal(1000) / (on + off)
        measured = (dec(t.result["taps"]) / dec(t.result["t_bulk_s"])) if (t.result and t.bulk_only) else None
        taps = rnd(measured, 1) if measured is not None and measured < commanded * Decimal("0.8") \
            else commanded
        if not t.bulk_only:
            mode = f"three-phase (salt {t.doc['covariates']['profile_source']['label']} settings)"
        elif t.u8 == first_bulk_only:
            mode = "bulk-only (new mode; taper and boost)"
        elif tilt > 40 and rpm > 100:
            mode = "bulk-only (retry: steeper and faster)"
        else:
            mode = "bulk-only"
        note, what = notes(t, dict(
            ch=ch, targets=targets, blocks=blocks, e3_last=e3_last, e3_in_bulk=e3_in_bulk,
            fix=cov["de4dd913"]["firmware_fix"].split()[0], de_avg=de_avg, de_w=de_w,
            bulk_settled=bulk_settled, de_fine=de_trickle + de_tap, de_trickle=de_trickle, de_tap=de_tap,
            a_m6=a_m6, a_t6=a_t6, a_t0=a_t0, a_after=a_after, first10=first10, freed=freed,
            s5_avg=s5_avg, fell=fell, prezero=prezero, count_prezero=count_prezero))
        err = "" if t.result is None else fmt_err((t.delivered - t.aim) * 1000)
        trial_rows.append({
            "trial_uuid8": t.u8,
            "started_utc": t.started.strftime("%Y-%m-%dT%H:%M:%SZ"),
            "charge": t.container.label,
            "campaign_id": t.doc["campaign_id"],
            "source_ref": branch[t.folder],
            "source_path": recs.rel(t.json_path),
            "mode": mode,
            "tilt_deg": compact(tilt),
            "auger_rpm": compact(rpm),
            "taps_per_s": compact(taps),
            "aim_g": fmt(t.aim, 4),
            "status": t.status,
            "delivered_g": fmt(t.delivered, 4),
            "error_vs_aim_mg": err,
            "note": note,
            "result_final_g": fmt(t.result["final_g"], 4) if t.result else "",
            "readback_g": fmt(t.readback, 4) if t.readback is not None else "",
            "delivered_source": t.delivered_src,
            "taps_per_s_measured": fmt(measured, 2) if measured is not None else "",
            "trickle_tilt_deg": compact(t.num("trickle_tilt_deg")),
            "tap_tilt_deg": compact(t.num("tap_tilt_deg")),
            "taper_start_g": compact(t.num("bulk_taper_start_g")) if t.bulk_only else "",
            "min_rpm": compact(t.num("bulk_min_rpm")) if t.bulk_only else "",
            "boost_s": compact(t.num("bulk_boost_s")) if t.bulk_only else "",
            "max_passes": compact(t.num("bulk_max_passes")) if t.bulk_only else "",
            "timeout_s": compact(t.num("dose_timeout_s")),
            "settings_source": f"[set] echoes, {recs.ref(t.log_path, min(v[1] for v in t.sets.values()), max(v[1] for v in t.sets.values()))}; aim {recs.ref(t.log_path, t.aim_line)}",
        })
        if t.bulk_only and tilt == 40 and rpm == 100 and taps == 2:
            settings_tex = r"bulk only, 40$^\circ$"
        else:
            settings_tex = f"{compact(tilt)}$^\\circ$, {compact(rpm)} rpm, {compact(taps)} taps/s"
        tex_rows.append(f"{t.u8} & {t.container.tex} & {settings_tex} & {fmt(t.aim, 4)} & "
                        f"{fmt(t.delivered, 4)} & {t.status.replace('-', ' ')} & {what} \\\\")

    # ---- rows of charges.csv
    charge_rows, tex_charge_rows = [], []
    for x in charges:
        c = x["c"]
        dates = sorted({t.started.date() for t in x["doses"]} |
                       {s.ts.date() for b in x["blocks"] for s in b.segs})
        target, cup_plug = x["target"], x["cup_plug"]
        issue = re.search(r"(?:PR|issue) #(\d+)", cov[x["doses"][0].u8]["requested_by"]).group(1)
        if c.key == "8g":
            tdef = f"{fmt(target, 4)} g asked for (3e7490c2's aim, {recs.ref(t8[0].log_path, t8[0].aim_line)})"
            comp = f"{fmt(target, 1)} g charge"
        else:
            w = w75 if c.key == "75wt" else w15
            tdef = (f"powder / (cup + plug + powder) = {compact(w * 100)} wt%: "
                    f"{compact(w)}/{compact(1 - w)} x {fmt(cup_plug, 4)} g"
                    + (f" ({compact(op['cup75_cup_g'].value)} g cup + {compact(op['cup75_plug_g'].value)} g computed plug)"
                       if c.key == "75wt" else " (cup weighed with its plug)"))
            comp = f"{fmt(x['total'] * 100 / (cup_plug + x['total']), 3)} wt%"
        ledger = " + ".join(
            f"{fmt(t.value, 4)} ({'operator input' if t.operator else short(t.ref)})"
            + (" [unconfirmed]" if t.unconfirmed else "") for t in x["ledger"])
        if x["unconf"] and not count_prezero:
            ledger += " (unconfirmed term left out)"
        steps = hand_steps_text(c.key, x, blocks, op)
        without = x["total"] - x["unconf"] if count_prezero else x["total"]
        charge_rows.append({
            "charge": c.charge_label,
            "dates": dates[0].isoformat() + (f" to {dates[-1].isoformat()}" if len(dates) > 1 else ""),
            "issue": f"#{issue}",
            "target_powder_g": fmt(target, 4),
            "powder_in_cup_g": fmt(x["total"], 4),
            "error_mg": sfmt((x["total"] - target) * 1000, 1),
            "composition": comp,
            "executor_trials": str(len(x["doses"])),
            "hand_driven_steps": steps,
            "target_definition": tdef,
            "cup_plug_g": fmt(cup_plug, 4) if cup_plug is not None else "",
            "wt_pct": fmt(x["total"] * 100 / (cup_plug + x["total"]), 4) if cup_plug is not None else "",
            "ledger": ledger,
            "closed_loop_g": fmt(x["closed"], 4),
            "hand_driven_g": fmt(x["hand"], 4),
            "other_g": fmt(x["other"], 4),
            "other_note": "; ".join(f"{sfmt(d, 4)} g: {residual_text(t, d)}" for t, d in x["residuals"])
                          or "none",
            "unconfirmed_g": fmt(x["unconf"], 4) if x["unconf"] else "",
            "powder_without_unconfirmed_g": fmt(without, 4) if x["unconf"] else "",
            "error_without_unconfirmed_mg": sfmt((without - target) * 1000, 1) if x["unconf"] else "",
            "wt_pct_without_unconfirmed": fmt(without * 100 / (cup_plug + without), 4) if x["unconf"] else "",
            "check_weighing": check_weighing_text(c.key, x, op),
        })
        d0, d1 = dates[0], dates[-1]
        check(d0.year == d1.year and d0.month == d1.month, "a container's dates fall in one month")
        date_tex = (f"{d0.day}" + (f"--{d1.day}" if d1 != d0 else "") + f" {MONTHS[d0.month - 1]} {d0.year}")
        hand_tex = ", ".join(b.spec.tex for b in x["blocks"]) or "none"
        tex_charge_rows.append(f"{c.tex_charge} & {date_tex} & {fmt(target, 4)} & {fmt(x['total'], 4)} & "
                               f"{sfmt((x['total'] - target) * 1000, 1)} & {len(x['doses'])} & {hand_tex} \\\\")

    # ---- the report
    R("")
    R("== Trials (trials.csv): aim, RESULT, readback, delivered")
    for t in trials:
        R(f"  {t.u8} {t.container.key:4} aim {fmt(t.aim, 4)} ({short(recs.ref(t.log_path, t.aim_line))}) "
          f"status {t.status}")
        R(f"      RESULT final_g: {fmt(t.result['final_g'], 5) if t.result else '-'}"
          f"{' (' + short(t.result_ref(recs)) + ')' if t.result else ''}; baseline "
          f"{compact(t.baseline * 1000)} mg ({short(t.baseline_ref)})")
        R(f"      readback: {fmt(t.readback, 5) if t.readback is not None else '-'}"
          f"{' = ' + t.readback_src if t.readback_src else ''}")
        R(f"      delivered {fmt(t.delivered, 4)} from the {'readback' if t.u8 in DELIVERED_FROM_READBACK else 'RESULT'}"
          + (f"; error vs aim {fmt_err((t.delivered - t.aim) * 1000)} mg" if t.result else ""))
    R("")
    R("== Containers (charges.csv): ledgers")
    for x in charges:
        c = x["c"]
        R(f"  {c.charge_label}: target {fmt(x['target'], 6)} g")
        for term in x["ledger"]:
            flag = " [unconfirmed" + ("; counted]" if count_prezero else "; left out]") if term.unconfirmed else ""
            R(f"      {fmt(term.value, 5):>9} g  {term.label}{flag}  <- {short(term.ref) if not term.operator else term.ref}")
        R(f"      total {fmt(x['total'], 5)} g -> {fmt(x['total'], 4)} g, error "
          f"{fmt((x['total'] - x['target']) * 1000, 2)} mg -> {sfmt((x['total'] - x['target']) * 1000, 1)} mg"
          + (f"; {fmt(x['total'] * 100 / (x['cup_plug'] + x['total']), 4)} wt%" if x["cup_plug"] else ""))
    R(f"  15 wt% cup, the balance's own sum before the operator weighed it: "
      f"{fmt(blocks['10-20c'].end_g, 4)} ({short(blocks['10-20c'].end_ref)}) + {fmt(d7.delivered, 4)} + "
      f"{fmt(n9.delivered, 4)} = {fmt(balance15, 4)} g; the operator's {fmt(weighed, 4)} g is "
      f"{fmt((weighed - balance15) * 1000, 1)} mg of that")

    R("")
    R("== (a) Composition: powder / (cup + plug + powder)")
    for key in ("75wt", "15wt"):
        x = ch[key]
        R(f"  {x['c'].label}: target {fmt(x['target'], 6)} g = {compact(w75 if key == '75wt' else w15)}"
          f"/{compact(1 - (w75 if key == '75wt' else w15))} x {fmt(x['cup_plug'], 4)} g; powder "
          f"{fmt(x['total'], 4)} g = {fmt(x['total'] * 100 / (x['cup_plug'] + x['total']), 4)} wt%, "
          f"error {sfmt((x['total'] - x['target']) * 1000, 2)} mg "
          f"({sfmt((x['total'] - x['target']) * 100 / x['target'], 3)}%)")
    x = ch["15wt"]
    wo = x["total"] - x["unconf"] if count_prezero else x["total"]
    wi = x["total"] if count_prezero else x["total"] + x["unconf"]
    for label, m in (("counting", wi), ("leaving out", wo)):
        R(f"  15 wt% cup {label} the {fmt(x['unconf'], 4)} g read before 5851b6d6 ({short(prezero_ref)}): "
          f"{fmt(m, 4)} g, {fmt(m * 100 / (x['cup_plug'] + m), 4)} wt%, error "
          f"{sfmt((m - x['target']) * 1000, 2)} mg ({sfmt((m - x['target']) * 100 / x['target'], 3)}%)")

    R("")
    R("== (b) Where each container's powder came from")
    for x in charges:
        tot = x["total"]
        R(f"  {x['c'].label}: closed-loop {fmt(x['closed'], 4)} g ({fmt(x['closed'] * 100 / tot, 1)}%), "
          f"hand-driven {fmt(x['hand'], 4)} g ({fmt(x['hand'] * 100 / tot, 1)}%), other "
          f"{fmt(x['other'], 4)} g ({fmt(x['other'] * 100 / tot, 1)}%) of {fmt(tot, 4)} g")
        for t, d in x["residuals"]:
            R(f"      other {sfmt(d, 4)} g: {residual_text(t, d)}")
        for b in x["blocks"]:
            R(f"      block {b.spec.key}: {fmt(b.start_g, 4)} ({short(b.start_ref)}) -> {fmt(b.end_g, 4)} "
              f"({short(b.end_ref)}) = {fmt(b.gain, 4)} g")
            for label, gain, g1, ref, _ in b.phases:
                R(f"          {label}: {sfmt(gain, 4)} g (to {fmt(g1, 4)}, {short(ref)})")
            for cat, gain in sorted(b.categories().items()):
                R(f"          by motion: {cat}: {sfmt(gain, 4)} g")
    R(f"  stepwise reverse dose's own record: {fmt(rev_out.steps[0][3], 4)} -> {fmt(rev_out.steps[-1][4], 4)} g"
      f" = {fmt(stepwise_own, 4)} g ({short(recs.ref(rev_out.path, rev_out.steps[0][0], rev_out.steps[-1][0]))})")

    R("")
    R("== (c) Reverse turns")
    R(f"  20 Oct, 7.5 wt% cup: {compact(freed['turns_before'])} reverse turns at 0 deg added "
      f"{fmt((freed['g_before'] - b20.start_g) * 1000, 1)} mg ({short(b20.start_ref)} -> "
      f"{short(freed['ref_before'])}); the next half turn freed the outlet "
      f"({fmt(freed['g_before'], 4)} -> {fmt(freed['g'], 4)} g, {short(freed['ref'])})")
    R(f"      from that half turn on: {compact(after_turns)} turns, {fmt(after_gain * 1000, 1)} mg, "
      f"{fmt(after_gain * 1000 / after_turns, 1)} mg per turn (to {short(b20.phases[0][3])})")
    R("  A/B test at 0 deg (stable reads in the 02:40:59 session):")
    for label, turns, gain, per, ref in ab:
        R(f"      {label}: {compact(turns)} turns, {sfmt(gain * 1000, 1)} mg"
          + (f", {fmt(per, 2)} mg per turn ({fmt(per, 1)} to one decimal, half up)" if per is not None else "")
          + f"  ({short(ref)})")
    R(f"  stepwise reverse dose: {len(halves)} half turns, median {fmt(median(halves), 1)} mg "
      f"({fmt(min(halves), 1)}-{fmt(max(halves), 1)} mg; about {fmt(2 * median(halves), 0)} mg per turn), then "
      f"{len(smaller)} smaller steps; {'; '.join(text for _, text in rev_out.tail[:1])} "
      f"({short(recs.ref(rev_out.path, rev_out.tail[0][0]))})")
    R("  20 Oct, second stall (15 wt% cup, after cb3096e9), by session:")
    for r_ in runs(b20c.intervals):
        turns = ""
        if r_["fwd"] or r_["rev"]:
            turns = f" {compact(r_['rev'] / 360)} rev + {compact(r_['fwd'] / 360)} fwd turns,"
        R(f"      {session_hms(r_['seg'])} {r_['cat']}:{turns} {r_['taps']} t, {sfmt((r_['g1'] - r_['g0']) * 1000, 1)} mg "
          f"({fmt(r_['g0'], 4)} -> {fmt(r_['g1'], 4)}, {short(recs.ref(r_['seg'].path, r_['line']))})")
    R(f"      unclog_dose.py: {len(unc_out.steps)} steps, {compact(unc_deg / 360)} reverse turns, "
      f"{fmt(unc_gain * 1000, 1)} mg ({fmt(unc_gain * 1000 / (unc_deg / 360), 1)} mg per turn); steps "
      f"median {fmt(median(unc_steps), 1)} mg, largest {fmt(max(unc_steps), 1)} mg "
      f"({short(recs.ref(unc_out.path, unc_out.steps[0][0], unc_out.steps[-1][0]))})")
    R(f"      reverse turns at 0 deg that session: {compact(rev_turns_0_20c)}; then d737cec5 {d7.status} and "
      f"9480b818 {n9.status}; then, per 5851b6d6's covariates.requested_by: "
      f"\"{cov['5851b6d6']['requested_by'].split(': ', 1)[1][:60]}...\"")

    R("")
    R("== (d) Check weighing after filling")
    for key, exp_label, expected in (
            ("15wt", "with plug", ch["15wt"]["cup_plug"] + ch["15wt"]["total"]),
            ("75wt", "cup without plug", op["cup75_cup_g"].value + ch["75wt"]["total"])):
        inp = op["cup15_check_weighing_g" if key == "15wt" else "cup75_check_weighing_g"]
        R(f"  {ch[key]['c'].label}: expected {fmt(expected, 4)} g ({exp_label}); operator input "
          f"{inp.key} = {compact(inp.value) if inp.value is not None else 'blank (none recorded)'}")
        for hit in scan_records(records_root, expected):
            R(f"      mention: {hit}")

    R("")
    R("== (e) Settings of each dose ([set] echoes in its serial log)")
    for row in trial_rows:
        R(f"  {row['trial_uuid8']} {row['mode']}: bulk {row['tilt_deg']} deg (fine {row['trickle_tilt_deg']}, tap "
          f"{row['tap_tilt_deg']}), {row['auger_rpm']} rpm, {row['taps_per_s']} taps/s"
          + (f" (measured {row['taps_per_s_measured']})" if row["taps_per_s_measured"] else "")
          + (f", taper over the last {row['taper_start_g']} g to {row['min_rpm']} rpm, boost {row['boost_s']} s, "
             f"{row['max_passes']} pass(es)" if row["taper_start_g"] else "")
          + f", timeout {row['timeout_s']} s")

    R("")
    R("== (f) Audit items")
    R(f"  de4dd913 bulk: {fmt(bulk_settled, 5)} g settled in t_bulk {compact(de.result['t_bulk_s'])} s = "
      f"{fmt(de_avg, 1)} mg/s on average ({short(de.result_ref(recs))})")
    for w, rates in de_w.items():
        vals = [x[2] for x in rates]
        R(f"      {w} s windows from the first poll: {fmt(min(vals), 1)}-{fmt(max(vals), 1)} mg/s "
          f"({', '.join(fmt(v_, 1) for v_ in vals)})")
    R(f"  de4dd913 at the 10 deg trickle and 15 deg tap tilts: trickle {sfmt(de_trickle * 1000, 2)} mg, "
      f"tap {sfmt(de_tap * 1000, 2)} mg, together {fmt((de_trickle + de_tap) * 1000, 2)} mg "
      f"(RESULT stop_events and final_g); to the readback {fmt((de.readback - bulk_settled) * 1000, 1)} mg")
    R(f"  3e7490c2: last bulk poll at {compact(e3_last[1])} s ({short(recs.ref(e3.log_path, e3_last[0]))}), "
      f"first at {compact(e3_first[1])} s ({short(recs.ref(e3.log_path, e3_first[0]))}): the MemoryError "
      f"({short(recs.ref(e3.log_path, e3.memerr_line))}) came {compact(e3_last[1])} s into the dose, "
      f"{compact(e3_in_bulk)} s into the bulk phase")
    R(f"  cb3096e9 0.4302 g: reversing at 0 deg {fmt(rev0_20c, 4)} g; by motion: "
      + ", ".join(f"{k} {fmt(v_, 4)}" for k, v_ in sorted(cats.items())))
    R(f"  a5fdadaa: {fmt(a_m6 * 1000, 1)} mg by {compact(a_t6 - a_t0)} s after the first poll, then "
      f"{fmt(a_after, 2)} mg/s to the end")
    R("  first-window rates (10 s / 20 s from the first poll): "
      + ", ".join(f"{u} {fmt(first10[u], 1)} / {fmt(first20[u], 1)} mg/s" for u in first10))
    R("  first 30 s window at or below 2 mg/s: " + ", ".join(
        f"{u} {compact(f_[0])}-{compact(f_[1])} s ({fmt(f_[2], 2)} mg/s)" if f_ else f"{u} none"
        for u, f_ in fell.items()))
    R(f"  5851b6d6: {fmt(s5_avg, 1)} mg/s over the dose ({compact(s5.result['t_total_s'])} s), "
      f"{fmt(s5_bulk, 1)} mg/s over its bulk phase ({compact(s5.result['t_bulk_s'])} s); top-up steps added "
      f"{fmt(top_steps_gain * 1000, 1)} mg ({short(recs.ref(top_out.path, top_out.steps[0][0], top_out.steps[-1][0]))})")
    for hit in paper_mentions():
        R(f"  paper: {hit}")

    # ---- outputs
    trials_csv = to_csv(trial_rows)
    charges_csv = to_csv(charge_rows)
    tex_trials = tex_float_trials(tex_rows, len(trials))
    tex_charges = tex_float_charges(tex_charge_rows, len(charges), caption_unconfirmed(ch["15wt"], count_prezero))
    outputs = {OUT_TRIALS: trials_csv, OUT_CHARGES: charges_csv,
               OUT_TEX_TRIALS: tex_trials, OUT_TEX_CHARGES: tex_charges}

    R("")
    R("== Differences from the files on disk")
    for path, key in ((OUT_TRIALS, "trial_uuid8"), (OUT_CHARGES, "charge")):
        for line in diff_csv(path, outputs[path], key):
            R(f"  {line}")
    R("")
    R("== Differences from the inline tables in paper/si.tex")
    for label, text in (("tbl:al4047", tex_trials), ("tbl:al4047charges", tex_charges)):
        for line in diff_si(label, text):
            R(f"  {line}")
    return Build(R, outputs, trial_rows, charge_rows)


# --------------------------------------------------------------------------- prose

def notes(t: Trial, v: dict) -> tuple[str, str]:
    """(trials.csv note, tbl:al4047 'What happened') for one dose.  The words are written here;
    every number in them comes from the records."""
    ch, blocks = v["ch"], v["blocks"]
    u = t.u8
    if u == "3e7490c2":
        when, inbulk = compact(rnd(v["e3_last"][1], 0)), compact(rnd(v["e3_in_bulk"], 0))
        return (f"telemetry MemoryError ended the dose {when} s in ({inbulk} s into the bulk phase); "
                f"mass read from the balance (fixed in {v['fix']})",
                f"A telemetry memory error ended the dose {when}~s after it started")
    if u == "de4dd913":
        w30 = [x[2] for x in v["de_w"][30]]
        return (f"bulk fed {fmt(v['bulk_settled'], 3)} g in {fmt(t.result['t_bulk_s'], 0)} s "
                f"({fmt(v['de_avg'], 1)} mg/s on average, {fmt(min(w30), 0)}-{fmt(max(w30), 0)} mg/s over 30 s "
                f"windows); a partial clog let only {fmt(v['de_fine'] * 1000, 1)} mg through at the "
                f"{compact(t.num('trickle_tilt_deg'))} and {compact(t.num('tap_tilt_deg'))} deg trickle and tap "
                f"tilts ({fmt(v['de_trickle'] * 1000, 1)} and {fmt(v['de_tap'] * 1000, 1)} mg)",
                f"The bulk fed {fmt(v['de_avg'], 0)}~mg~s$^{{-1}}$ on average; at the shallower fine and tap "
                f"tilts a partial clog let through only {fmt(v['de_fine'] * 1000, 0)}~mg")
    if u == "56a01060":
        x = ch["8g"]
        return (f"{fmt(t.result['t_total_s'], 0)} s; the charge totalled {fmt(x['total'], 4)} g for "
                f"{fmt(x['target'], 4)} g",
                f"{fmt(t.result['t_total_s'], 0)}~s; the charge totalled {fmt(x['total'], 4)}~g")
    if u == "a5fdadaa":
        return (f"{fmt(v['a_m6'] * 1000, 0)} mg in the first 6 s, then about {fmt(v['a_after'], 0)} mg/s: "
                f"outlet blocked by coarse agglomerates",
                f"{fmt(v['a_m6'] * 1000, 0)}~mg in 6~s, then about {fmt(v['a_after'], 0)}~mg~s$^{{-1}}$: "
                f"outlet blocked")
    if u == "b13e5997":
        return ("steeper tilt, faster rotation and faster taps did not clear the outlet",
                "Steeper and faster did not clear the outlet")
    if u == "f6a3403f":
        b, x = blocks["10-20b"], ch["75wt"]
        turns = fmt(v["freed"]["turns_before"], 0)
        parts = ", ".join(f"{label} {fmt(gain, 4)} g" for label, gain, *_ in b.phases)
        return (f"then about {turns} reverse turns at 0 deg freed the outlet; hand-driven steps added "
                f"{fmt(b.gain, 4)} g ({parts}); cup at {fmt(x['total'], 4)} g for {fmt(x['target'], 4)} g",
                f"Then {turns} reverse turns at 0$^\\circ$ freed the outlet; hand-driven steps added "
                f"{fmt(b.gain, 4)}~g, {fmt(b.phases[-1][1], 4)}~g of it in a stepwise reverse dose")
    if u == "cb3096e9":
        b = blocks["10-20c"]
        cats = b.categories()
        order = sorted(cats, key=motion_order)
        parts = ", ".join(f"{fmt(cats[k], 4)} g {motion_words(k)}" for k in order)
        f_ = v["fell"][u]
        check(f_ is not None and 120 <= f_[0] <= 180, "cb3096e9 fed 2 mg/s or less from 2-3 min on")
        return (f"flow fell to about 1 mg/s within 2-3 min; hand-driven steps then added {fmt(b.gain, 4)} g: "
                f"{parts}",
                f"Flow fell to about 1~mg~s$^{{-1}}$ in 2--3~min; hand-driven steps then added "
                f"{fmt(b.gain, 4)}~g, {fmt(cats['reverse at 0 deg'], 4)}~g of it from reverse turns")
    if u == "d737cec5":
        check(t.status == "timeout", "d737cec5 timed out")
        return (f"{compact(t.num('dose_timeout_s'))} s dose timeout", f"{compact(t.num('dose_timeout_s'))}~s limit")
    if u == "9480b818":
        r = ", ".join(fmt(v["first10"][k], 0) for k in v["first10"])
        check(list(v["first10"].values()) == sorted(v["first10"].values(), reverse=True),
              "each restart began slower")
        return (f"each restart began slower ({r} mg/s); an operator then cleared large particles from the auger",
                "Each restart began slower; a team member then cleared the auger")
    if u == "5851b6d6":
        b, x = blocks["10-20d"], ch["15wt"]
        tilt = compact(t.num("bulk_tilt_deg"))
        alt = x["total"] - x["unconf"] if v["count_prezero"] else x["total"] + x["unconf"]
        alt_words = "was not" if v["count_prezero"] else "was"
        return (f"{fmt(t.result['t_total_s'], 0)} s at about 25 mg/s; a stepwise top-up at {tilt} deg added "
                f"{fmt(b.gain, 4)} g; cup at {fmt(x['total'], 4)} g for {fmt(x['target'], 4)} g "
                f"({fmt(alt, 4)} g if the {fmt(v['prezero'], 4)} g read before the dose {alt_words} powder)",
                f"{fmt(t.result['t_total_s'], 0)}~s; a stepwise top-up at {tilt}$^\\circ$ added {fmt(b.gain, 4)}~g")
    raise BuildError(f"no note for {u}")


MOTIONS = ("reverse", "forward", "rocking")


def motion_order(cat: str):
    """Reverse, forward, rocking at each plate angle in turn, then 'auger stopped'."""
    if cat == "auger stopped":
        return (1, Decimal(0), 0)
    kind, _, angle = cat.partition(" at ")
    return (0, Decimal(angle.split()[0]), MOTIONS.index(kind))


def motion_words(cat: str) -> str:
    if cat == "auger stopped":
        return "with the auger stopped"
    kind, _, angle = cat.partition(" at ")
    return {"reverse": "reversing", "forward": "turning forward", "rocking": "rocking"}[kind] + f" at {angle}"


def hand_steps_text(key: str, x: dict, blocks: dict, op: dict) -> str:
    if key == "8g":
        return "none"
    if key == "75wt":
        b = blocks["10-20b"]
        return (f"{fmt(op['cup75_leak_g'].value, 4)} g leaked in at fitting (operator); hand-driven steps on 20 Oct "
                f"added {fmt(b.gain, 4)} g: " + ", ".join(f"{label} {fmt(g, 4)} g" for label, g, *_ in b.phases))
    c, d = blocks["10-20c"], blocks["10-20d"]
    cats = c.categories()
    order = sorted(cats, key=motion_order)
    return (f"after cb3096e9, hand-driven steps added {fmt(c.gain, 4)} g ("
            + ", ".join(f"{fmt(cats[k], 4)} g {motion_words(k)}" for k in order)
            + f"); operator cleared the auger and weighed the cup; stepwise top-up of {fmt(d.gain, 4)} g at "
              f"{compact(d.spec.start_angle)} deg")


def residual_text(term: Term, d: Decimal) -> str:
    if term.operator and not term.covers:
        return term.label
    if term.unconfirmed:
        return term.label + " (counted as powder; unconfirmed)"
    if term.operator:
        return "the operator's weighing less what the balance had counted for the same steps"
    return (f"fell or settled after {term.label.split(',')[0].split()[0]}'s RESULT, before the reading the ledger "
            f"counts")


def check_weighing_text(key: str, x: dict, op: dict) -> str:
    if key == "8g":
        return "none recorded"
    inp = op["cup15_check_weighing_g" if key == "15wt" else "cup75_check_weighing_g"]
    if key == "15wt":
        expected = x["cup_plug"] + x["total"]
        what = "with its plug"
    else:
        expected = op["cup75_cup_g"].value + x["total"]
        what = "without its plug"
    if inp.value is None:
        return f"none recorded ({fmt(expected, 4)} g expected {what})"
    return f"{fmt(inp.value, 4)} g ({sfmt((inp.value - expected) * 1000, 1)} mg vs {fmt(expected, 4)} g expected {what})"


# --------------------------------------------------------------------------- scans of the records and paper

def scan_records(root: Path, expected: Decimal) -> list[str]:
    """Every number within 0.2 g of `expected` (3 or more decimals, not a time) in the records."""
    pat = re.compile(r"(?<![\d.:])(\d{2}\.\d{3,})(?![\d])")
    hits = []
    for folder in (CHARGE8, CUPS):
        for p in sorted((root / folder).rglob("*")):
            if not p.is_file() or p.suffix.lower() in (".png", ".jpg", ".jpeg", ".gif", ".mp4"):
                continue
            for n, line in enumerate(p.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
                for m in pat.finditer(line):
                    if abs(Decimal(m.group(1)) - expected) <= Decimal("0.2"):
                        s = max(0, m.start() - 50)
                        hits.append(f"data/opt/{p.relative_to(root).as_posix()}:{n}: ...{line[s:m.end() + 30]}...")
    return hits


def paper_mentions() -> list[str]:
    """Issue and pull-request wording in the paper's Al 4047 text: the si.tex section, and the
    main.tex lines that mention Al 4047."""
    out = []
    pat = re.compile(r"GitHub issue|#131|pull request|issue")
    if SI_TEX.is_file():
        lines = SI_TEX.read_text(encoding="utf-8").splitlines()
        start = next((i for i, l in enumerate(lines) if l.startswith(r"\section{Al~4047")), None)
        if start is not None:
            end = next((i for i in range(start + 1, len(lines)) if lines[i].startswith(r"\section{")),
                       len(lines))
            out.append(f"si.tex:{start + 1}-{end}: the Al 4047 section")
            for i in range(start, end):
                if pat.search(lines[i]):
                    out.append(f"  si.tex:{i + 1}: {lines[i].strip()}")
    if MAIN_TEX.is_file():
        lines = MAIN_TEX.read_text(encoding="utf-8").splitlines()
        hits = [i + 1 for i, l in enumerate(lines) if "4047" in l]
        out.append("main.tex lines that mention Al 4047: " + ", ".join(map(str, hits)))
        for i in hits:
            for m in pat.finditer(lines[i - 1]):
                out.append(f"  main.tex:{i}: ...{lines[i - 1][max(0, m.start() - 40):m.end() + 20]}...")
    found = [h for h in out if "131" in h or "GitHub issue" in h]
    out.append("'GitHub issue' or #131 in that text: " + ("; ".join(found) if found else "none"))
    return out


# --------------------------------------------------------------------------- output text

def to_csv(rows: list[dict]) -> str:
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=list(rows[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    return buf.getvalue()


HEADER_TEX = f"% Generated by {SCRIPT} -- do not edit by hand.\n"


def tex_float_trials(rows: list[str], n: int) -> str:
    return HEADER_TEX + "\n".join([
        r"\begin{table}[htbp]",
        r"\small",
        rf"\caption{{The {NUMBER_WORDS[n]} closed-loop Al~4047 doses. Aim is the mass the dose was asked",
        r"for (often 100~mg short of the remainder, to be finished by hand-driven steps);",
        r"delivered is the mass over the dose's own tare. Tilt, auger speed, and tap rate",
        r"are those of the bulk phase.}",
        r"\label{tbl:al4047}",
        r"\footnotesize\setlength{\tabcolsep}{3pt}",
        r"\begin{tabular*}{\textwidth}{@{\extracolsep{\fill}}llp{2.3cm}cccp{4.4cm}}",
        r"\toprule",
        r"Dose & Container & Settings & Aim (g) & Delivered (g) & Status & What happened \\",
        r"\midrule",
        *rows,
        r"\bottomrule",
        r"\end{tabular*}",
        r"\end{table}",
    ]) + "\n"


def tex_signed(mg: Decimal) -> str:
    """A signed mass in running text: $-$76.3 or $+$0.2."""
    s = sfmt(mg, 1)
    return f"${s[0]}${s[1:]}"


def caption_unconfirmed(x15: dict, count_prezero: bool) -> list[str]:
    """The charges caption's last sentence: the 15 wt% cup's unconfirmed term, both ways."""
    u = fmt(x15["unconf"] * 1000, 1)
    if count_prezero:
        alt = x15["total"] - x15["unconf"]
        return [rf"carries about $\pm$1--2~mg. The 15~wt\% cup's total counts {u}~mg on the",
                rf"balance as powder; without it, the cup holds {fmt(alt, 4)}~g "
                rf"({tex_signed((alt - x15['target']) * 1000)}~mg).}}"]
    alt = x15["total"] + x15["unconf"]
    return [rf"carries about $\pm$1--2~mg. The 15~wt\% cup's total leaves out {u}~mg on the",
            rf"balance; counting it as powder, the cup holds {fmt(alt, 4)}~g "
            rf"({tex_signed((alt - x15['target']) * 1000)}~mg).}}"]


def tex_float_charges(rows: list[str], n: int, last_caption_lines: list[str]) -> str:
    return HEADER_TEX + "\n".join([
        r"\begin{table}[htbp]",
        r"\small",
        rf"\caption{{The {NUMBER_WORDS[n]} Al~4047 containers. The composition targets follow the",
        r"spread's definition, powder / (cup + plug + powder); the 7.5~wt\% cup's plug mass",
        r"is a computed value, and the 15~wt\% cup was weighed with its plug. Each net mass",
        *last_caption_lines,
        r"\label{tbl:al4047charges}",
        r"\footnotesize\setlength{\tabcolsep}{3pt}",
        r"\begin{tabular*}{\textwidth}{@{\extracolsep{\fill}}lccccc p{3.2cm}}",
        r"\toprule",
        r"Container & Date & Target (g) & Powder in it (g) & Error (mg) & Closed-loop doses & Hand-driven steps \\",
        r"\midrule",
        *rows,
        r"\bottomrule",
        r"\end{tabular*}",
        r"\end{table}",
    ]) + "\n"


# --------------------------------------------------------------------------- comparisons

def diff_csv(path: Path, new_text: str, key: str) -> list[str]:
    name = path.relative_to(REPO).as_posix()
    if not path.is_file():
        return [f"{name}: new file"]
    old = list(csv.DictReader(io.StringIO(path.read_text(encoding="utf-8"), newline="")))
    new = list(csv.DictReader(io.StringIO(new_text, newline="")))
    out = []
    if old and new:
        added = [c for c in new[0] if c not in old[0]]
        dropped = [c for c in old[0] if c not in new[0]]
        if added:
            out.append(f"{name}: new columns {', '.join(added)}")
        if dropped:
            out.append(f"{name}: dropped columns {', '.join(dropped)}")
    olds = {r[key]: r for r in old}
    for r in new:
        o = olds.get(r[key])
        if o is None:
            out.append(f"{name}: new row {r[key]}")
            continue
        for col, val in r.items():
            if col in o and o[col] != val:
                out.append(f"{name} {r[key]} {col}: {o[col]!r} -> {val!r}")
    for k in olds:
        if k not in {r[key] for r in new}:
            out.append(f"{name}: dropped row {k}")
    if path.read_text(encoding="utf-8") != new_text and not out:
        out.append(f"{name}: same cells, different text (quoting or line endings)")
    return out or [f"{name}: no change"]


def diff_si(label: str, new_text: str) -> list[str]:
    if not SI_TEX.is_file():
        return ["paper/si.tex not found"]
    lines = SI_TEX.read_text(encoding="utf-8").splitlines()
    name = "table_al4047" if label == "tbl:al4047" else "table_al4047_charges"
    inputs = [i + 1 for i, l in enumerate(lines) if l.strip() == rf"\input{{v2/tables/{name}}}"]
    if inputs:
        return [f"si.tex:{inputs[0]} inputs v2/tables/{name}.tex"]
    at = next((i for i, l in enumerate(lines) if l.strip() == rf"\label{{{label}}}"), None)
    if at is None:
        return [f"si.tex has neither the inline {label} nor an \\input of it"]
    begin = max(i for i in range(at) if lines[i].startswith(r"\begin{table}"))
    end = next(i for i in range(at, len(lines)) if lines[i].startswith(r"\end{table}"))
    old = lines[begin:end + 1]
    new = new_text.splitlines()[1:]
    out = [f"{label}: inline in si.tex:{begin + 1}-{end + 1}"]
    if len(old) != len(new):
        out.append(f"  {len(old)} lines in si.tex, {len(new)} generated")
    for op_, i1, i2, j1, j2 in difflib.SequenceMatcher(a=old, b=new, autojunk=False).get_opcodes():
        if op_ == "equal":
            continue
        if op_ == "replace" and i2 - i1 == j2 - j1:
            for k in range(i2 - i1):
                a, b = old[i1 + k], new[j1 + k]
                ca, cb = a.split(" & "), b.split(" & ")
                if len(ca) == len(cb) > 1:
                    for j, (x, y) in enumerate(zip(ca, cb)):
                        if x != y:
                            out.append(f"  si.tex:{begin + 1 + i1 + k} {ca[0]} column {j + 1}: {x!r} -> {y!r}")
                else:
                    out.append(f"  si.tex:{begin + 1 + i1 + k}: {a!r} -> {b!r}")
            continue
        for k in range(i1, i2):
            out.append(f"  si.tex:{begin + 1 + k} removed: {old[k]!r}")
        for k in range(j1, j2):
            out.append(f"  generated line {k + 1} added: {new[k]!r}")
    if len(out) == 1:
        out.append("  identical")
    return out


# --------------------------------------------------------------------------- main

def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--records", type=Path, default=REPO / "data" / "opt",
                    help="the data/opt folder holding the record folders (default: this repository's)")
    ap.add_argument("--check", action="store_true", help="compare with the files on disk; write nothing")
    ap.add_argument("--quiet", action="store_true", help="do not print the report")
    args = ap.parse_args(argv)
    root = args.records.resolve()
    if not (root / CHARGE8).is_dir() or not (root / CUPS).is_dir():
        raise BuildError(f"{root} does not hold {CHARGE8}/ and {CUPS}/")
    b = build(root)                      # everything is computed and checked before anything is written
    if not args.quiet:
        print("\n".join(b.report))
    stale = [p for p, text in b.outputs.items()
             if not p.is_file() or p.read_text(encoding="utf-8") != text]
    if args.check:
        for p in stale:
            print(f"out of date: {p.relative_to(REPO).as_posix()}")
        return 1 if stale else 0
    for p, text in b.outputs.items():
        p.parent.mkdir(parents=True, exist_ok=True)
        with p.open("w", encoding="utf-8", newline="\n") as fh:
            fh.write(text)
    if not args.quiet:
        print("\nwrote " + ", ".join(p.relative_to(REPO).as_posix() for p in b.outputs))
    return 0


if __name__ == "__main__":
    sys.exit(main())
