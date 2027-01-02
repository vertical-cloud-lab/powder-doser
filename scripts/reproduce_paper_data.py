#!/usr/bin/env python3
"""Rebuild every data figure and table of the paper in a clean copy, offline,
and compare the results with the committed files.

    python scripts/reproduce_paper_data.py              # about a minute
    python scripts/reproduce_paper_data.py --keep       # keep the copy and the logs
    python scripts/reproduce_paper_data.py --only auger --only "Table 4"

1. Copies the repository's tracked files (``git ls-files``; every file except
   .git/ where git or .git is missing) into a new temporary directory.  Your
   tree is only read, and the script checks afterwards that no tracked file in
   it changed.
2. Runs each script that makes a data figure or table in that copy, upstream
   tables first (the order of STEPS), with git and the network unusable, so
   that any leftover dependency on either fails loudly:
   - the copy has no .git, and a ``git`` that exits 1 comes first on PATH;
   - each script runs in a new network namespace with no network:
     ``unshare`` where the kernel lets users create namespaces, else
     ``bwrap`` (bubblewrap), which also mounts your tree read-only;
   - in any case a sitecustomize.py on PYTHONPATH makes every Python socket
     connection (except local Unix sockets) and name lookup raise.
3. Compares every file a script wrote that is in the repository with the
   committed file: PDFs by their extracted text and by every page rendered at
   100 dpi (a PDF's bytes carry its creation date), PNGs by their pixels, and
   everything else (CSV, TeX, JSON, Markdown) byte for byte.
4. Prints one row per item (same, differs, failed, or skipped with the reason)
   and exits 1 if anything differs or failed.

Not run: build_ai_usage.py, which counts agent requests through the GitHub API
with an authenticated gh; the SI figure of AI usage is rebuilt from its
committed CSV snapshot instead.  The stepped-tilt figure (Fig. 8) needs
pdflatex (with pgfplots) on PATH; without it that row is skipped and the
figure's CSVs are still rebuilt and compared.  If pdflatex is a wrapper that
runs a container, the container's network is not covered by step 2.

Needs: numpy, pandas, matplotlib, pillow, scipy, trimesh, shapely, networkx
and cascadio (the auger table), pymupdf (the PDF comparison), and gawk.
"""

from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
import tempfile
import time
from dataclasses import dataclass
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
PY = "{python}"                       # replaced by this interpreter
D = "paper/figures/data"
V = "paper/v2"
TIMEOUT_S = 1800
OLD_MTIME = 1_000_000_000             # set on every copied file, so any write shows


@dataclass
class Step:
    item: str                         # what the paper shows from it
    script: str                       # repository path of the script
    argv: tuple = ()                  # command; default: python <script name>
    cwd: str = ""                     # repository path to run in; default: the script's folder
    optional: bool = False            # skip, rather than fail, if the script is not in the tree
    skip: str = ""                    # reason not to run it
    tool_output: tuple = ()           # (tool, output, item): that output needs the tool on PATH


STEPS = [
    Step("Round-1 run tables (candidates/data/*.csv)", "paper/figures/candidates/build_dataset.py",
         argv=(PY, "paper/figures/candidates/build_dataset.py", "data/battery"), cwd="."),
    Step("Closed-loop dose tables (doses_all.csv, runs_all.csv)", f"{D}/build_closed_loop_doses.py"),
    Step("SI Fig. of dose traces; dose_phase_summary.csv", f"{D}/build_dose_traces.py"),
    Step("SI Fig. and Table of noise after actuation", f"{D}/build_post_actuation_noise.py"),
    Step("SI Table of operator tasks", f"{D}/build_operator_tasks.py"),
    Step("SI Table of dose accounting", f"{D}/build_dose_accounting.py"),
    Step("SI Table of composition error", f"{D}/composition_error.py"),
    Step("SI Table of protocol records", f"{D}/make_protocol_records_table.py"),
    Step("SI Table of the run inventory", f"{D}/make_run_inventory.py"),
    Step("SI Table of the design log", f"{D}/build_design_log_table.py"),
    Step("Auger section (checked by the auger table)", f"{D}/build_auger_section.py"),
    Step("SI Table of the auger comparison", f"{D}/build_auger_comparison.py"),
    Step("SI Figs. of bench noise and AI usage; SI Table of doses",
         "paper/figures/make_data_figures.py"),
    Step("Tables 1, 3; Figs. 6, 7; SI Figs. of revolution variation, dose time",
         f"{V}/make_results_figures.py"),
    Step("Figs. 1, 4, 5 (the Fig. 4c trace, the Fig. 5d labels)", f"{V}/make_photo_figures.py"),
    Step("Table 4 (AI tools)", f"{V}/make_tables.py"),
    Step("Fig. 8 data (stepped tilt, gawk)", f"{V}/data/stepped_tilt/build.sh", argv=("bash", "build.sh"),
         tool_output=("pdflatex", f"{V}/figures/steppedtilt.pdf", "Fig. 8 figure (pdflatex)")),
    Step("SI Tables of the Al 4047 trials and charges", f"{V}/data/al4047/build_al4047.py",
         optional=True),
    Step("SI Fig. of AI usage: its data (ai_usage_weekly.csv)", f"{D}/build_ai_usage.py",
         skip="needs an authenticated gh and the network; the SI figure is rebuilt "
              "from the committed CSV snapshot (make_data_figures.py above)"),
]

GIT_SHIM = """#!/bin/sh
echo "reproduce_paper_data: git is disabled in this run (git $*)" >&2
exit 1
"""

SITECUSTOMIZE = '''"""Written by scripts/reproduce_paper_data.py: no network in this run."""
import socket

_AF_UNIX = getattr(socket, "AF_UNIX", None)


def _guard(original):
    def method(self, address, *args):
        if self.family == _AF_UNIX:               # local sockets, e.g. multiprocessing
            return original(self, address, *args)
        raise OSError(f"reproduce_paper_data: network access is blocked ({address!r})")
    return method


def _no_lookup(*args, **kwargs):
    raise OSError("reproduce_paper_data: name lookup is blocked")


socket.socket.connect = _guard(socket.socket.connect)
socket.socket.connect_ex = _guard(socket.socket.connect_ex)
socket.getaddrinfo = socket.gethostbyname = socket.gethostbyname_ex = _no_lookup
'''


# ----------------------------------------------------------------------------
# the copy
# ----------------------------------------------------------------------------
def tracked_files(real: Path) -> tuple[list[str], str]:
    """Repository-relative paths of the files to copy, and how they were found."""
    if (real / ".git").exists() and shutil.which("git"):
        r = subprocess.run(["git", "-C", str(real), "ls-files", "-z"], capture_output=True)
        files = [f for f in r.stdout.decode("utf-8", "surrogateescape").split("\0") if f]
        if r.returncode == 0 and files:
            return files, "git ls-files"
    files = []
    for dirpath, dirs, names in os.walk(real):
        dirs[:] = sorted(d for d in dirs if d != ".git")
        files += [os.path.relpath(os.path.join(dirpath, n), real) for n in names]
    return sorted(files), "every file except .git/"


def make_copy(real: Path, files: list[str], dest: Path) -> list[str]:
    """Copy ``files`` from ``real`` to ``dest``; return the ones copied."""
    copied = []
    for rel in files:
        src = real / rel
        if not (src.is_file() or src.is_symlink()):
            continue                                # deleted in the working tree
        dst = dest / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst, follow_symlinks=False)
        if not dst.is_symlink():
            os.utime(dst, (OLD_MTIME, OLD_MTIME))
        copied.append(rel)
    return copied


def snapshot(root: Path, only: list[str] | None = None) -> dict[str, tuple[int, int]]:
    """{relative path: (size, mtime_ns)} of every file under ``root`` (or of ``only``)."""
    snap = {}
    if only is not None:
        for rel in only:
            try:
                st = os.stat(root / rel, follow_symlinks=False)
            except FileNotFoundError:
                continue
            snap[rel] = (st.st_size, st.st_mtime_ns)
        return snap
    for dirpath, dirs, names in os.walk(root):
        dirs[:] = [d for d in dirs if d != "__pycache__"]
        for n in names:
            if n.endswith(".pyc"):
                continue
            p = os.path.join(dirpath, n)
            st = os.stat(p, follow_symlinks=False)
            snap[os.path.relpath(p, root)] = (st.st_size, st.st_mtime_ns)
    return snap


# ----------------------------------------------------------------------------
# the sandbox
# ----------------------------------------------------------------------------
def _works(cmd: list[str]) -> bool:
    try:
        return subprocess.run(cmd, capture_output=True, timeout=30).returncode == 0
    except (OSError, subprocess.TimeoutExpired):
        return False


def network_jail(real: Path, tmp: Path) -> tuple[list[str], str]:
    """A command prefix that runs its command without network, and a description."""
    for prefix in (["unshare", "--net", "--map-current-user"], ["unshare", "-rn"]):
        if shutil.which("unshare") and _works(prefix + ["true"]):
            return prefix, " ".join(prefix)
    bwrap = ["bwrap", "--dev-bind", "/", "/", "--unshare-net", "--die-with-parent"]
    read_only = tmp.resolve() != real.resolve() and real.resolve() not in tmp.resolve().parents
    if read_only:
        bwrap += ["--ro-bind", str(real), str(real)]
    if shutil.which("bwrap") and _works(bwrap + ["true"]):
        return bwrap, "bwrap --unshare-net" + (", your tree read-only" if read_only else "")
    return [], "none at the OS level (unshare and bwrap are not usable here)"


# ----------------------------------------------------------------------------
# comparing
# ----------------------------------------------------------------------------
def _pixel_stats(a: bytes, b: bytes) -> str:
    import numpy as np
    x = np.frombuffer(a, np.uint8).astype(int)
    y = np.frombuffer(b, np.uint8).astype(int)
    d = np.abs(x - y)
    return f"{100 * np.count_nonzero(d) / d.size:.3f}% of values, max difference {d.max()}"


def compare_pdf(new: Path, old: Path) -> str:
    try:
        import pymupdf
    except ImportError:
        import fitz as pymupdf
    with pymupdf.open(new) as a, pymupdf.open(old) as b:
        if len(a) != len(b):
            return f"{len(a)} pages, committed {len(b)}"
        for k, (pa, pb) in enumerate(zip(a, b), start=1):
            if tuple(pa.rect) != tuple(pb.rect):
                return f"page {k}: size {tuple(pa.rect)[2:]}, committed {tuple(pb.rect)[2:]}"
            if pa.get_text() != pb.get_text():
                return f"page {k}: text differs"
            xa, xb = pa.get_pixmap(dpi=100), pb.get_pixmap(dpi=100)
            if (xa.width, xa.height, xa.n) != (xb.width, xb.height, xb.n):
                return f"page {k}: raster {xa.width}x{xa.height}, committed {xb.width}x{xb.height}"
            if xa.samples != xb.samples:
                return f"page {k}: pixels differ at 100 dpi ({_pixel_stats(xa.samples, xb.samples)})"
    return ""


def compare_image(new: Path, old: Path) -> str:
    from PIL import Image
    with Image.open(new) as a, Image.open(old) as b:
        if a.size != b.size:
            return f"size {a.size}, committed {b.size}"
        ra, rb = a.convert("RGBA").tobytes(), b.convert("RGBA").tobytes()
    return "" if ra == rb else f"pixels differ ({_pixel_stats(ra, rb)})"


def compare_bytes(new: Path, old: Path) -> str:
    a, b = new.read_bytes(), old.read_bytes()
    if a == b:
        return ""
    la, lb = a.splitlines(), b.splitlines()
    for k, (x, y) in enumerate(zip(la, lb), start=1):
        if x != y:
            return f"bytes differ from line {k}"
    return f"bytes differ ({len(la)} lines, committed {len(lb)})"


def compare(new: Path, old: Path) -> str:
    """'' if ``new`` matches the committed ``old``, else what differs."""
    ext = new.suffix.lower()
    if ext == ".pdf":
        return compare_pdf(new, old)
    if ext in (".png", ".jpg", ".jpeg", ".gif"):
        return compare_image(new, old)
    return compare_bytes(new, old)


# ----------------------------------------------------------------------------
# running
# ----------------------------------------------------------------------------
@dataclass
class Row:
    item: str
    script: str
    status: str                       # same / differs / failed / skipped
    detail: str = ""
    log: str = ""


def n_files(n: int) -> str:
    return f"{n} file" if n == 1 else f"{n} files"


def tail(path: Path, n: int = 12) -> str:
    lines = path.read_text(errors="replace").splitlines()
    return "\n".join(lines[-n:])


def run_step(step: Step, copy: Path, tracked: set[str], env: dict, jail: list[str],
             real: Path, logs: Path) -> list[Row]:
    rows = []
    extra = None
    if step.tool_output:
        tool, out, item = step.tool_output
        have = shutil.which(tool, path=env["PATH"])
        extra = Row(item, step.script, "skipped" if not have else "failed",
                    f"no {tool} on PATH" if not have else f"{out} not written")
    if step.skip:
        return [Row(step.item, step.script, "skipped", step.skip)]
    if not (copy / step.script).is_file():
        if step.optional:
            return [Row(step.item, step.script, "skipped", "script not in the repository (yet)")]
        return [Row(step.item, step.script, "failed", "script not in the repository")]
    cwd = copy / (step.cwd or str(Path(step.script).parent))
    argv = [sys.executable if a == PY else a for a in (step.argv or (PY, Path(step.script).name))]
    log = logs / (Path(step.script).stem + ".log")
    before = snapshot(copy)
    t0 = time.time()
    with open(log, "w") as fh:
        try:
            code = subprocess.run(jail + argv, cwd=cwd, env=env, stdout=fh, stderr=subprocess.STDOUT,
                                  timeout=TIMEOUT_S).returncode
        except subprocess.TimeoutExpired:
            code = f"timed out after {TIMEOUT_S} s"
    secs = time.time() - t0
    after = snapshot(copy)
    written = sorted(rel for rel, st in after.items() if before.get(rel) != st)
    deleted = sorted(rel for rel in before if rel not in after and rel in tracked)
    same, differ, new = [], [], []
    for rel in written:
        if rel not in tracked:
            new.append(rel)
            continue
        try:
            why = compare(copy / rel, real / rel)
        except Exception as e:                      # unreadable output counts as a difference
            why = f"could not compare ({type(e).__name__}: {e})"
        (differ if why else same).append((rel, why))
    differ += [(rel, "deleted") for rel in deleted]
    if extra is not None:
        mine = [x for x in same + differ if x[0] == step.tool_output[1]]
        same = [x for x in same if x[0] != step.tool_output[1]]
        differ = [x for x in differ if x[0] != step.tool_output[1]]
        if mine:
            rel, why = mine[0]
            extra.status, extra.detail = ("differs", f"{rel}: {why}") if why else ("same", rel)
    if code != 0:
        row = Row(step.item, step.script, "failed", f"exit {code}", tail(log))
    elif differ:
        row = Row(step.item, step.script, "differs",
                  "; ".join(f"{rel}: {why}" for rel, why in differ), tail(log))
    elif not same:
        row = Row(step.item, step.script, "failed", "wrote none of the repository's files", tail(log))
    else:
        row = Row(step.item, step.script, "same", n_files(len(same)))
    row.detail += f" ({secs:.0f} s)"
    if new:
        row.detail += f"; also wrote {n_files(len(new))} that are not in the repository"
    if extra is not None and extra.status == "failed" and code != 0:
        extra.detail = f"not reached ({step.script} failed)"
    rows.append(row)
    if extra is not None:
        rows.append(extra)
    return rows


def print_table(rows: list[Row]) -> None:
    head = ("Item", "Script", "Status", "Detail")
    widths = [max(len(head[0]), *(len(r.item) for r in rows)),
              max(len(head[1]), *(len(r.script) for r in rows)),
              max(len(head[2]), *(len(r.status) for r in rows))]
    fmt = "  ".join(f"{{:<{w}}}" for w in widths) + "  {}"
    print(fmt.format(*head))
    print(fmt.format(*("-" * w for w in widths), "-" * 6))
    for r in rows:
        print(fmt.format(r.item, r.script, r.status, r.detail))


def main() -> int:
    first, rest = __doc__.split("\n\n", 1)
    ap = argparse.ArgumentParser(description=" ".join(first.split()),
                                 formatter_class=argparse.RawDescriptionHelpFormatter,
                                 epilog=rest)
    ap.add_argument("--keep", action="store_true", help="keep the copy and the logs")
    ap.add_argument("--only", action="append", metavar="TEXT",
                    help="run only the steps whose item or script contains TEXT (repeatable)")
    args = ap.parse_args()
    steps = [s for s in STEPS
             if not args.only or any(t.lower() in (s.item + " " + s.script).lower() for t in args.only)]
    if not steps:
        ap.error("no step matches --only")

    real = REPO
    files, how = tracked_files(real)
    tmp = Path(tempfile.mkdtemp(prefix="reproduce-paper-data-"))
    copy, sandbox, logs = tmp / "repo", tmp / "sandbox", tmp / "logs"
    for d in (copy, sandbox / "bin", logs):
        d.mkdir(parents=True)
    (sandbox / "bin" / "git").write_text(GIT_SHIM)
    (sandbox / "bin" / "git").chmod(0o755)
    (sandbox / "sitecustomize.py").write_text(SITECUSTOMIZE)

    real_before = snapshot(real, files)
    print(f"Copying {len(files)} files ({how}) to {copy} ...", flush=True)
    copied = make_copy(real, files, copy)
    tracked = set(copied)
    jail, jail_name = network_jail(real, tmp)
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env["PATH"] = str(sandbox / "bin") + os.pathsep + env.get("PATH", "")
    env["PYTHONPATH"] = os.pathsep.join(filter(None, [str(sandbox), env.get("PYTHONPATH", "")]))
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    env["GIT_CEILING_DIRECTORIES"] = str(tmp)
    print(f"Network: blocked by {jail_name}, and by sitecustomize.py for Python")
    print(f"Git: no .git in the copy; {sandbox / 'bin' / 'git'} exits 1")
    print(f"Python: {sys.executable} ({sys.version.split()[0]})\n", flush=True)

    rows = []
    for step in steps:
        print(f"... {step.script}", flush=True)
        rows += run_step(step, copy, tracked, env, jail, real, logs)
    real_after = snapshot(real, files)
    touched = sorted(rel for rel in set(real_before) | set(real_after)
                     if real_before.get(rel) != real_after.get(rel))

    print()
    print_table(rows)
    bad = [r for r in rows if r.status in ("differs", "failed")]
    for r in bad:
        if r.log:
            print(f"\n--- {r.script} ({r.status}), end of its log:\n{r.log}")
    if touched:
        print(f"\nERROR: files in your tree changed during the run: {touched[:10]}")
    counts = {s: sum(r.status == s for r in rows) for s in ("same", "differs", "failed", "skipped")}
    print("\n" + ", ".join(f"{n} {s}" for s, n in counts.items()))
    if args.keep:
        print(f"Kept the copy and the logs in {tmp}")
    else:
        shutil.rmtree(tmp, ignore_errors=True)
        if bad:
            print("Run again with --keep to look at the copy and the full logs.")
    return 1 if bad or touched else 0


if __name__ == "__main__":
    sys.exit(main())
