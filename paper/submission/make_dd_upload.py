#!/usr/bin/env python3
"""Build the Digital Discovery upload ZIP from the journal sources in paper/.

What RSC asks for (Digital Discovery author guidelines, read 29 Dec 2026, saved in
paper/guidelines/):
  * LaTeX users "provide us with both the native files and a PDF file of your manuscript
    including all of your figures".
  * "The submission system allows for up to five files to be uploaded at once.
    Alternatively, a ZIP file containing up to 20 files can be uploaded. All files relating
    to a single manuscript should be uploaded simultaneously during one transaction."
  * Figures may be PDF at submission; TIFF at 600 dpi or more is asked for later.

main.tex includes 26 graphics files (19 figure panels and 7 RSC template graphics), too
many for one ZIP, so this script writes a flattened copy, manuscript.tex, that:
  * includes one multi-page PDF per figure (page k of figN.pdf is the k-th panel of
    Fig. N) and one PDF of the template graphics (rsc-template-graphics.pdf);
  * has the \\input tables, and the \\sessionlogs definition (ai_session_logs.tex), pasted in;
  * prints SI cross-references as numbers read from si.aux, so it needs no si.aux;
  * has every TeX comment removed (the comments hold internal notes);
  * takes its bibliography from manuscript.bbl (a copy of main.bbl), so no BibTeX run.
The text, figures and layout are otherwise those of main.tex.

It then checks the ZIP: unpacks it into an empty directory, compiles manuscript.tex there
three times with pdflatex alone, fails on an error, an undefined reference or a missing
file, compares every page with paper/main.pdf, rendered at 40 dpi, and fails if any PDF
in the ZIP has a Type 3 font (pdffonts). With MiKTeX, the cm-super package must be installed so
that the EC fonts of the template's sans-serif text embed as Type 1 rather than as bitmaps.

Last, it checks the ChemRxiv version (paper/chemrxiv/make_chemrxiv.py --check), which is built
from the same sources, and rebuilds it if any of them has changed.

SI Part 2 (paper/si_part2.pdf, "design discussion and AI sessions", built by
paper/si_part2/build_si_part2.py) goes in as a second ESI file, supplementary-information-part2.pdf
(Sterling, 30 Dec 2026, PR #242: the prompts, replies and discussion go in the SI as a PDF).

Run after building main.pdf, si.pdf, si_part2.pdf and cover_letter/cover_letter.pdf:
    python3 paper/submission/make_dd_upload.py
Needs pdflatex (set PDFLATEX to override; falls back to ~/bin/pdflatex), qpdf, pdftoppm,
pdfinfo, pdffonts and Pillow. Writes paper/submission/dd-upload/powder-doser-DD-upload.zip, a copy
of manuscript.tex for review, and FILES.md.
"""
import hashlib
import os
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

SUB = Path(__file__).resolve().parent
PAPER = SUB.parent
OUT = SUB / "dd-upload"
ZIPNAME = "powder-doser-DD-upload.zip"
PDFLATEX = (os.environ.get("PDFLATEX") or shutil.which("pdflatex")
            or str(Path.home() / "bin" / "pdflatex"))
TEMPLATE_PDF = "rsc-template-graphics.pdf"
STAMP = (2026, 12, 29, 0, 0, 0)  # fixed ZIP timestamps, so rebuilds are byte-identical


def die(msg):
    sys.exit(f"make_dd_upload: {msg}")


def run(cmd, cwd):
    env = dict(os.environ, PWD=str(cwd))  # the Docker pdflatex wrapper mounts $PWD
    return subprocess.run(cmd, cwd=cwd, env=env, capture_output=True, text=True)


def strip_comment(line):
    """Remove a TeX comment from one line, keeping a % that ends a line to swallow the
    newline (e.g. '...{1pt}%'). Escaped percent signs (\\%) are kept."""
    bs = 0
    for i, c in enumerate(line):
        if c == "%" and bs % 2 == 0:
            if i > 0 and line[i - 1] in " \t":
                return line[:i].rstrip()
            return line[: i + 1]
        bs = bs + 1 if c == "\\" else 0
    return line


def labels(aux):
    out = {}
    for m in re.finditer(r"^\\newlabel\{([^}]*)\}\{\{([^}]*)\}", aux.read_text(), re.M):
        out[m.group(1)] = m.group(2)
    return out


def resolve_graphic(name):
    p = PAPER / name
    if p.suffix:
        return p if p.exists() else None
    for ext in (".pdf", ".png", ".jpg"):
        if p.with_suffix(ext).exists():
            return p.with_suffix(ext)
    return None


def main():
    for f in ("main.tex", "main.bbl", "main.aux", "main.pdf", "si.aux", "si.pdf", "si_part2.pdf",
              "cover_letter/cover_letter.pdf"):
        if not (PAPER / f).exists():
            die(f"paper/{f} missing: build the manuscript, SI and cover letter first")
    tex = (PAPER / "main.tex").read_text()

    # 1. Paste in the \input tables.
    def inline(m):
        f = PAPER / (m.group(1) + ".tex")
        if not f.exists():
            die(f"table {f} not found")
        return "%\n" + f.read_text().rstrip("\n") + "\n"
    tex = re.sub(r"\\input\{(v2/tables/[A-Za-z0-9_]+)\}", inline, tex)
    # ... and the definition of \sessionlogs, the one phrase for where the AI session logs are.
    tex, n = re.subn(r"\\input\{ai_session_logs\}",
                     lambda m: "%\n" + (PAPER / "ai_session_logs.tex").read_text().rstrip("\n") + "\n",
                     tex)
    if n != 1:
        die(f"expected main.tex to read ai_session_logs.tex once, found {n}")

    # 2. Remove comments and the xr machinery; print SI cross-references as numbers.
    lines = []
    for line in tex.split("\n"):
        if re.match(r"^[ \t]*%", line):
            continue
        lines.append(strip_comment(line))
    tex = "\n".join(lines)
    for pat in (r"\\usepackage\{xr\}\n", r"\\externaldocument\[SI-\]\{si\}\n",
                r"\\newcommand\{\\siref\}\[1\]\{\\ref\*\{SI-#1\}\}\n"):
        tex, n = re.subn(pat, "", tex)
        if n != 1:
            die(f"expected one line matching {pat!r}, found {n}")
    si = labels(PAPER / "si.aux")

    def siref(m):
        if m.group(1) not in si:
            die(f"unresolved \\siref{{{m.group(1)}}}")
        return si[m.group(1)]
    tex = re.sub(r"\\siref\{([^}]*)\}", siref, tex)

    # 3. Map every \includegraphics to a page of one combined PDF per figure.
    main_labels = labels(PAPER / "main.aux")
    figs = []  # (start, end, number) of each figure environment
    for m in re.finditer(r"\\begin\{figure\*?\}(.*?)\\end\{figure\*?\}", tex, re.S):
        lab = re.search(r"\\label\{([^}]*)\}", m.group(1))
        if not lab or lab.group(1) not in main_labels:
            die(f"figure without a resolvable label near: {m.group(1)[:80]!r}")
        figs.append((m.start(), m.end(), main_labels[lab.group(1)]))
    pages = {}  # output file -> list of (source pdf, page)
    repl = []   # (start, end, new text)
    for m in re.finditer(r"\\includegraphics(\[([^\]]*)\])?\{([^}]*)\}", tex):
        opts = [o.strip() for o in (m.group(2) or "").split(",") if o.strip()]
        page = 1
        for o in list(opts):
            if o.startswith("page="):
                page = int(o.split("=", 1)[1])
                opts.remove(o)
        src = resolve_graphic(m.group(3))
        if src is None:
            die(f"graphic {m.group(3)} not found")
        if m.group(3).startswith("head_foot/"):
            out = TEMPLATE_PDF
        else:
            fig = [n for (a, b, n) in figs if a <= m.start() < b]
            if not fig:
                die(f"graphic {m.group(3)} is outside any figure environment")
            out = f"fig{fig[0]}.pdf"
        if src.suffix != ".pdf":
            die(f"graphic {src} is not a PDF")
        pages.setdefault(out, []).append((src, page))
        k = len(pages[out])
        # Braced, because the template's title block sits inside \twocolumn[...], whose
        # optional argument would otherwise end at the "]" of [page=k].
        repl.append((m.start(), m.end(),
                     "{\\includegraphics[" + ",".join([f"page={k}"] + opts) + "]{" + out + "}}"))
    for a, b, new in reversed(repl):
        tex = tex[:a] + new + tex[b:]
    if re.search(r"siref|\\input\{|head_foot/|v2/figures/|externaldocument", tex):
        die("leftover \\siref, \\input, head_foot/, v2/figures/ or \\externaldocument")

    # 4. Assemble the files.
    stage = Path(tempfile.mkdtemp(prefix="dd-stage-"))
    (stage / "manuscript.tex").write_text(tex)
    shutil.copy(PAPER / "main.bbl", stage / "manuscript.bbl")
    for out, srcs in pages.items():
        cmd = ["qpdf", "--empty", "--pages"]
        for src, page in srcs:
            cmd += [str(src), str(page)]
        cmd += ["--", str(stage / out)]
        r = subprocess.run(cmd, capture_output=True, text=True)
        if r.returncode not in (0, 3):  # 3 = warnings only
            die(f"qpdf failed for {out}: {r.stderr}")
    shutil.copy(PAPER / "si.pdf", stage / "supplementary-information.pdf")
    shutil.copy(PAPER / "si_part2.pdf", stage / "supplementary-information-part2.pdf")
    shutil.copy(PAPER / "cover_letter" / "cover_letter.pdf", stage / "cover-letter.pdf")

    # 5. Compile manuscript.tex alone, from the staged files only.
    check = Path(tempfile.mkdtemp(prefix="dd-check-"))
    for f in stage.iterdir():
        if f.suffix in (".tex", ".bbl") or f.name.startswith(("fig", "rsc-template")):
            shutil.copy(f, check / f.name)
    for _ in range(3):
        r = run([PDFLATEX, "-interaction=nonstopmode", "-halt-on-error", "manuscript"], check)
        if r.returncode != 0:
            die(f"manuscript.tex does not compile; see {check}/manuscript.log")
    log = (check / "manuscript.log").read_text(errors="ignore")
    bad = [l for l in log.splitlines()
           if re.search(r"undefined references|Citation .* undefined|Reference .* undefined"
                        r"|not found|Rerun to get", l)]
    if bad:
        die("warnings in the clean build:\n" + "\n".join(bad[:10]))
    shutil.copy(check / "manuscript.pdf", stage / "manuscript.pdf")

    # 6. Page-by-page comparison with the journal build.
    def npages(p):
        out = subprocess.run(["pdfinfo", str(p)], capture_output=True, text=True).stdout
        return int(re.search(r"Pages:\s+(\d+)", out).group(1))
    n_new, n_old = npages(stage / "manuscript.pdf"), npages(PAPER / "main.pdf")
    if n_new != n_old:
        die(f"manuscript.pdf has {n_new} pages, main.pdf {n_old}")
    from PIL import Image, ImageChops
    cmp_dir = Path(tempfile.mkdtemp(prefix="dd-cmp-"))
    subprocess.run(["pdftoppm", "-r", "40", "-png", str(stage / "manuscript.pdf"),
                    str(cmp_dir / "new")], check=True)
    subprocess.run(["pdftoppm", "-r", "40", "-png", str(PAPER / "main.pdf"),
                    str(cmp_dir / "old")], check=True)
    worst = 0.0
    for a in sorted(cmp_dir.glob("new-*.png")):
        b = cmp_dir / a.name.replace("new-", "old-")
        ia, ib = Image.open(a).convert("L"), Image.open(b).convert("L")
        if ia.size != ib.size:
            die(f"page size differs on {a.name}")
        d = ImageChops.difference(ia, ib)
        mean = sum(i * c for i, c in enumerate(d.histogram())) / (ia.size[0] * ia.size[1])
        worst = max(worst, mean)
    if worst > 0.5:
        die(f"manuscript.pdf differs from main.pdf (worst mean pixel difference {worst:.2f})")

    # 6b. Scalable fonts only: no Type 3 font in any PDF of the ZIP, the manuscript compiled
    #     from the ZIP included. Type 3 fonts are bitmaps (pdfTeX's EC fonts when cm-super is
    #     missing) or matplotlib's default embedding, and pdftotext drops their ligatures.
    for f in sorted(stage.glob("*.pdf")):
        out = subprocess.run(["pdffonts", str(f)], capture_output=True, text=True).stdout
        t3 = sorted({l.split()[0] for l in out.splitlines()[2:] if " Type 3 " in l})
        if t3:
            die(f"Type 3 fonts in {f.name}: {', '.join(t3)}. Install cm-super (MiKTeX: "
                "miktex packages install cm-super) and give matplotlib pdf.fonttype 42")

    # 7. ZIP (flat, fixed order and timestamps) and the file list.
    order = (["manuscript.pdf", "supplementary-information.pdf",
              "supplementary-information-part2.pdf", "cover-letter.pdf",
              "manuscript.tex", "manuscript.bbl"]
             + sorted([f for f in pages if f.startswith("fig")],
                      key=lambda s: int(re.sub(r"\D", "", s)))
             + [TEMPLATE_PDF])
    if len(order) > 20:
        die(f"{len(order)} files: RSC's limit is 20 per ZIP")
    OUT.mkdir(exist_ok=True)
    zpath = OUT / ZIPNAME
    with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for name in order:
            info = zipfile.ZipInfo(name, STAMP)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            z.writestr(info, (stage / name).read_bytes())
    shutil.copy(stage / "manuscript.tex", OUT / "manuscript.tex")

    what = {
        "manuscript.pdf": "Main document (PDF of the manuscript with all figures)",
        "supplementary-information.pdf": "Supplementary Information (ESI) for review",
        "supplementary-information-part2.pdf": ("Supplementary Information (ESI), Part 2: design "
                                                "discussion and AI sessions"),
        "cover-letter.pdf": "Cover letter",
        "manuscript.tex": "LaTeX source of the manuscript (native file)",
        "manuscript.bbl": "Bibliography for manuscript.tex (native file)",
        TEMPLATE_PDF: "RSC template graphics used by manuscript.tex (native file)",
    }
    rows = []
    for name in order:
        data = (stage / name).read_bytes()
        desc = what.get(name)
        if desc is None:
            n = re.sub(r"\D", "", name)
            k = len(pages[name])
            desc = f"Figure {n}" + (f" ({k} panels, one per page)" if k > 1 else "")
        rows.append(f"| `{name}` | {desc} | {len(data) / 1e6:.2f} MB | "
                    f"`{hashlib.sha256(data).hexdigest()[:16]}` |")
    zsize = zpath.stat().st_size / 1e6
    (OUT / "FILES.md").write_text(
        "# Digital Discovery upload ZIP\n\n"
        f"[`{ZIPNAME}`]({ZIPNAME}): {len(order)} files, {zsize:.1f} MB. RSC's limit is 20 files "
        "per ZIP. Built by [`../make_dd_upload.py`](../make_dd_upload.py), which also compiled "
        "`manuscript.tex` from the ZIP alone (three pdflatex runs, no BibTeX) and matched "
        f"every one of its {n_new} pages to `paper/main.pdf`. "
        "[`manuscript.tex`](manuscript.tex) is a copy for review.\n\n"
        "| File | What it is (ScholarOne file designation) | Size | SHA-256 (first 16) |\n"
        "|---|---|---|---|\n" + "\n".join(rows) + "\n")
    print(f"{zpath.relative_to(PAPER.parent)}: {len(order)} files, {zsize:.1f} MB; "
          f"{n_new} pages, worst page difference {worst:.3f}")

    # 8. The session-logs phrase: the Markdown and JSON copies must match ai_session_logs.tex.
    if subprocess.run([sys.executable, str(SUB / "sync_session_logs.py"), "--check"]).returncode:
        die("a copy of the session-logs phrase is stale; run paper/submission/sync_session_logs.py")

    # 9. The ChemRxiv version (paper/chemrxiv/) is built from the same main.tex and si.pdf.
    #    Rebuild it here if it is out of date, so that the two versions cannot drift apart.
    chx = PAPER / "chemrxiv" / "make_chemrxiv.py"
    if subprocess.run([sys.executable, str(chx), "--check"]).returncode != 0:
        print("make_dd_upload: rebuilding the ChemRxiv version")
        if subprocess.run([sys.executable, str(chx)]).returncode != 0:
            die("the ChemRxiv build failed")
    for d in (stage, check, cmp_dir):
        shutil.rmtree(d, ignore_errors=True)


if __name__ == "__main__":
    main()
