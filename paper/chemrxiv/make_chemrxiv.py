#!/usr/bin/env python3
"""Build the ChemRxiv preprint of the paper from the journal source, paper/main.tex.

ChemRxiv posts the PDF exactly as uploaded and asks authors not to use journal templates or
logos, so this version is a plain one-column PDF (preamble.tex) with the same text, figures,
tables and references as the journal version. None of its text is kept here: the title,
authors, affiliations and abstract are read from main.tex's title block, and the body is
main.tex from "%%%MAIN TEXT%%%%" to the end, with only these changes:
  * the \\input tables are pasted in, and each \\siref{...} becomes its SI number (si.aux);
  * figure* and table* become figure and table, placed [!htbp]: in main.tex each float
    already follows the paragraph that first cites it, so it lands near that paragraph;
  * \\balance (for two columns) is dropped, and figure paths are flattened to figures/;
  * each tabular* is set at the journal's text width and scaled down to fit (preamble.tex);
  * the affiliations, set as footnotes in the journal version, go under the author list,
    with the e-mail addresses on a line for the corresponding authors;
  * the SI note drops the journal's placeholder "See DOI" and says that the SI is posted
    with the preprint;
  * TeX comments are removed (they hold internal notes).
The SI is paper/si.pdf, copied unchanged; it has no journal template either.

The phrase that says where the AI session logs are, \\sessionlogs, is defined once in
paper/ai_session_logs.tex (read by main.tex's preamble), so it is added to the preamble here.

Drift guard: SOURCES.sha256 lists the SHA-256 of every input (main.tex, si.tex, si.pdf,
references.bib, rsc.bst, ai_session_logs.tex, the tables and figures, preamble.tex and this
script) and of every output. "--check" recomputes them and fails if an input has changed since
the last build or an output no longer matches, so a stale preprint cannot pass unnoticed.
make_dd_upload.py runs the check, and rebuilds this version when it fails.

Checks on every build: a pdflatex error, an undefined reference or citation, a missing file
or a line more than 3 pt too wide; every main-text label numbered as in the journal build (main.aux),
because the SI cites main-text figures and tables by number; every image in the PDF at
300 ppi or more as placed; no journal placeholder ("Journal Name", "00.0000") in the text; no
Type 3 fonts in the preprint or the SI (pdffonts; with MiKTeX, install the cm-super package so
the EC fonts embed as Type 1); and the title and abstract in CHEMRXIV-SUBMISSION.md the same
as main.tex's (also with --check).

Usage, after building si.pdf and main.pdf (so that si.aux and main.aux are current):
    python3 paper/chemrxiv/make_chemrxiv.py           # build
    python3 paper/chemrxiv/make_chemrxiv.py --check   # exit 1 if the outputs are stale
Needs pdflatex and bibtex (PDFLATEX and BIBTEX override; falls back to ~/bin, where the
MiKTeX Docker wrappers of paper/v2/tools/ go), pdftotext, pdfimages and pdffonts (poppler-utils).
"""
import hashlib
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

CHX = Path(__file__).resolve().parent
PAPER = CHX.parent
REPO = PAPER.parent
NAME = "powder-doser-chemrxiv"
OUT_TEX = CHX / f"{NAME}.tex"
OUT_PDF = CHX / f"{NAME}.pdf"
OUT_SI = CHX / f"{NAME}-SI.pdf"
STAMP = CHX / "SOURCES.sha256"
LOGS_DEF = PAPER / "ai_session_logs.tex"  # \sessionlogs, the one phrase for where the AI logs are
MIN_PPI = 300


def tool(name):
    return (os.environ.get(name.upper()) or shutil.which(name)
            or str(Path.home() / "bin" / name))


def die(msg):
    sys.exit(f"make_chemrxiv: {msg}")


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def type3_fonts(pdf):
    """Names of the Type 3 fonts in a PDF (pdffonts): bitmap fonts, such as the EC fonts that
    pdfTeX renders from METAFONT when cm-super is missing, or matplotlib's default font
    embedding. Text set in them extracts badly (pdftotext drops their ligatures)."""
    out = subprocess.run(["pdffonts", str(pdf)], capture_output=True, text=True).stdout
    return sorted({l.split()[0] for l in out.splitlines()[2:] if " Type 3 " in l})


def rel(p):
    return Path(p).resolve().relative_to(REPO).as_posix()


def one(pattern, text, what):
    m = re.findall(pattern, text, flags=re.M)
    if len(m) != 1:
        die(f"{what}: expected one match in main.tex, found {len(m)}")
    return m[0]


def strip_comments(text):
    """Drop comment lines and trailing comments, keeping an unescaped % that ends a line
    right after text (it suppresses the line-end space) and every escaped \\%."""
    out = []
    for line in text.split("\n"):
        if re.match(r"^\s*%", line):
            continue
        bs = 0
        for i, c in enumerate(line):
            if c == "%" and bs % 2 == 0:
                line = line[:i].rstrip() if i and line[i - 1] in " \t" else line[:i + 1]
                break
            bs = bs + 1 if c == "\\" else 0
        out.append(line)
    return "\n".join(out)


def inputs_of(main):
    """Tables and figures that the body of main.tex uses, as paths."""
    tables = [PAPER / f"{t}.tex" for t in re.findall(r"\\input\{(v2/tables/[A-Za-z0-9_]+)\}", main)]
    figs = sorted({PAPER / f for f in re.findall(
        r"\\includegraphics(?:\[[^\]]*\])?\{(v2/figures/[^}]+)\}",
        main + "".join(t.read_text(encoding="utf-8") for t in tables))})
    return tables, figs


def generate(main, si_labels):
    title = one(r"^\\includegraphics\{head_foot/DOI\} & \\noindent\\LARGE\{\\textbf\{(.*)\}\} \\\\$",
                main, "title")
    authors = one(r"^ & \\noindent\\large\{(.*)\} \\\\$", main, "authors")
    abstract = one(r"^\\includegraphics\{head_foot/dates\} & \\noindent\\normalsize\{(.*)\} \\\\$",
                   main, "abstract")
    affils = re.findall(r"^\\footnotetext\{\\textit\{\$\^\{([a-z])\}\$~(.*)\}\}$", main, flags=re.M)
    if len(affils) < 1:
        die("no affiliation footnotes found in main.tex")
    sinote = one(r"^\\footnotetext\{\\dag~Supplementary Information available: (.*)\}$",
                 main, "SI note")
    sinote = re.sub(r" See DOI: [0-9./]+\.$", "", sinote)
    if "DOI" in sinote:
        die("placeholder DOI left in the SI note")
    emails, aff_lines = [], []
    for letter, text in sorted(affils):
        m = re.search(r"\s*E-mail: (.*)$", text)
        if m:
            emails.append(m.group(1).rstrip("."))
            text = text[:m.start()]
        aff_lines.append(f"$^{{{letter}}}$~{text}")
    if not emails:
        die("no e-mail addresses found in the affiliations")

    start = main.index("%%%MAIN TEXT%%%%\n") + len("%%%MAIN TEXT%%%%\n")
    end = main.rindex("\\end{document}")
    body = main[start:end]
    body = re.sub(r"\\input\{(v2/tables/[A-Za-z0-9_]+)\}",
                  lambda m: (PAPER / f"{m.group(1)}.tex").read_text(encoding="utf-8").rstrip("\n"),
                  body)
    body = strip_comments(body)

    def siref(m):
        if m.group(1) not in si_labels:
            die(f"SI label {m.group(1)} not in si.aux; build si.tex first")
        return si_labels[m.group(1)]
    body = re.sub(r"\\siref\{([^}]*)\}", siref, body)
    body = re.sub(r"\\ref\*?\{SI-([^}]*)\}", siref, body)
    body = re.sub(r"\\begin\{(figure|table)\*?\}(\[[^\]]*\])?", r"\\begin{\1}[!htbp]", body)
    body = re.sub(r"\\end\{(figure|table)\*\}", r"\\end{\1}", body)
    body = re.sub(r"^\\balance\s*$\n?", "", body, flags=re.M)
    n = len(re.findall(r"\\begin\{tabular\*\}", body))
    body, k = re.subn(r"\\begin\{tabular\*\}\{([0-9.]*)\\textwidth\}",
                      r"\\begin{adjustbox}{max width=\\linewidth,center}\\begin{tabular*}{\1\\journaltextwidth}", body)
    body, m = re.subn(r"\\end\{tabular\*\}", r"\\end{tabular*}\\end{adjustbox}", body)
    if not n == k == m:
        die(f"{n} tabular* environments, {k} widths rewritten, {m} ends: expected all equal")
    body = body.replace("{v2/figures/", "{figures/")
    body = re.sub(r"\n{3,}", "\n\n", body).strip("\n")
    for bad in ("\\siref", "{SI-", "head_foot", "{v2/", "\\input{", "twocolumn"):
        if bad in body:
            die(f"leftover {bad!r} in the body")

    preamble = strip_comments((CHX / "preamble.tex").read_text(encoding="utf-8")).strip("\n")
    # \sessionlogs (where the AI session logs are) is defined once, in ai_session_logs.tex,
    # which main.tex reads in its preamble; the body and the SI note print it.
    if "\\input{ai_session_logs}" not in main:
        die("main.tex no longer reads ai_session_logs.tex")
    logs_def = strip_comments(LOGS_DEF.read_text(encoding="utf-8")).strip("\n")
    pdftitle = re.sub(r"\$\^\\dag\$", "", title)
    names = re.sub(r"\\textit\{(\$[^$]*\$)\}", r"\1", authors)
    names = re.sub(r"\$[^$]*\$", "", names).replace(", and ", ", ").replace(" and ", ", ")
    if re.search(r"[\\${}^]", names):
        die(f"could not read the author names from {authors!r}")
    return "\n".join([
        "% Generated by make_chemrxiv.py from ../main.tex; do not edit. Edit main.tex and rerun.",
        preamble,
        logs_def,
        "\\hypersetup{pdftitle={%s}, pdfauthor={%s}}" % (pdftitle, names),
        "",
        "\\begin{document}",
        "",
        "\\begin{center}",
        "{\\LARGE\\bfseries %s\\par}" % title,
        "\\vspace{14pt}",
        "{\\large %s\\par}" % authors,
        "\\vspace{10pt}",
        "{\\small " + "\\\\\n".join(aff_lines + [
            "$^{\\ast}$~Corresponding authors. E-mail: " + ", ".join(emails)]) + "\\par}",
        "\\end{center}",
        "\\footnotetext{\\dag~Supplementary Information (SI), posted with this preprint as a "
        "separate file: %s}" % sinote,
        "",
        "\\begin{abstract}",
        "\\noindent %s" % abstract,
        "\\end{abstract}",
        "",
        body,
        "",
        "\\end{document}",
        "",
    ])


def plain(tex):
    """The abstract as plain text, for the submission form (as in DD-SUBMISSION.md)."""
    return (tex.replace(r"$\pm$", "\u00b1").replace(r"\%", "%").replace(r"\$", "$")
            .replace("--", "\u2013").replace("~", " "))


def check_fields(main):
    """CHEMRXIV-SUBMISSION.md must give main.tex's title and abstract."""
    md = (CHX / "CHEMRXIV-SUBMISSION.md").read_text(encoding="utf-8")
    title = one(r"^\\includegraphics\{head_foot/DOI\} & \\noindent\\LARGE\{\\textbf\{(.*)\}\} \\\\$",
                main, "title").replace(r"$^\dag$", "")
    abstract = plain(one(r"^\\includegraphics\{head_foot/dates\} & \\noindent\\normalsize\{(.*)\} \\\\$",
                         main, "abstract"))
    if re.search(r"[\\{}^]|\$(?![0-9])", abstract):  # a $ before a digit is a price
        die("TeX left in the plain abstract; extend plain() in make_chemrxiv.py")
    m = re.search(r"\*\*Abstract\*\*.*?```\n(.*?)\n```", md, flags=re.S)
    if not m or m.group(1) != abstract:
        die("the abstract in CHEMRXIV-SUBMISSION.md is not main.tex's; paste in:\n" + abstract)
    if f"`{title}`" not in md:
        die("the title in CHEMRXIV-SUBMISSION.md is not main.tex's: " + title)


def run(cmd, cwd):
    env = dict(os.environ, PWD=str(cwd))  # the Docker wrappers mount $PWD
    return subprocess.run(cmd, cwd=cwd, env=env, capture_output=True, text=True)


def labels(aux):
    out = {}
    for line in Path(aux).read_text(encoding="utf-8", errors="replace").splitlines():
        m = re.match(r"\\newlabel\{([^}]*)\}\{\{([^}]*)\}", line)
        if m and not m.group(1).startswith("sub@") and "@cref" not in m.group(1):
            out[m.group(1)] = m.group(2)
    return out


def stamp_inputs(main):
    tables, figs = inputs_of(main)
    files = ([PAPER / "main.tex", PAPER / "si.tex", PAPER / "si.pdf", PAPER / "references.bib",
              PAPER / "rsc.bst", LOGS_DEF, CHX / "preamble.tex", Path(__file__).resolve()]
             + tables + figs)
    return [(rel(f), sha(f)) for f in files]


def check():
    if not STAMP.exists():
        die(f"{rel(STAMP)} missing; run make_chemrxiv.py")
    want = {}
    for line in STAMP.read_text().splitlines():
        if line and not line.startswith("#"):
            h, p = line.split(None, 1)
            want[p.strip()] = h
    main = (PAPER / "main.tex").read_text(encoding="utf-8")
    check_fields(main)
    have = dict(stamp_inputs(main))
    for p in (OUT_TEX, OUT_PDF, OUT_SI):
        have[rel(p)] = sha(p) if p.exists() else "missing"
    stale = sorted(p for p in set(want) | set(have) if want.get(p) != have.get(p))
    if stale:
        print("make_chemrxiv: the ChemRxiv version is out of date; changed since its build:",
              file=sys.stderr)
        for p in stale:
            print(f"  {p}", file=sys.stderr)
        print("Rebuild it: python3 paper/chemrxiv/make_chemrxiv.py", file=sys.stderr)
        sys.exit(1)
    print(f"make_chemrxiv: up to date with main.tex ({len(want)} files checked)")


def build():
    for f in ("si.aux", "main.aux", "si.pdf"):
        if not (PAPER / f).exists():
            die(f"paper/{f} missing; build si.tex and main.tex first")
    main = (PAPER / "main.tex").read_text(encoding="utf-8")
    check_fields(main)
    tex = generate(main, labels(PAPER / "si.aux"))
    tables, figs = inputs_of(main)

    work = Path(tempfile.mkdtemp(prefix="chemrxiv-"))
    (work / "figures").mkdir()
    for f in figs:
        shutil.copy(f, work / "figures" / f.name)
    for f in ("references.bib", "rsc.bst"):
        shutil.copy(PAPER / f, work / f)
    (work / f"{NAME}.tex").write_text(tex, encoding="utf-8")
    pdflatex = [tool("pdflatex"), "-interaction=nonstopmode", "-halt-on-error", NAME]
    for step in ("pdflatex", "bibtex", "pdflatex", "pdflatex", "pdflatex"):
        r = run(pdflatex if step == "pdflatex" else [tool("bibtex"), NAME], work)
        if r.returncode != 0:
            die(f"{step} failed; see {work / (NAME + '.log')}\n{r.stdout[-2000:]}")
    log = (work / f"{NAME}.log").read_text(encoding="latin-1")
    problems = [l for l in log.splitlines()
                if re.search(r"undefined|Rerun to get|not found|Missing|^! ", l)]
    over = [float(x) for x in re.findall(r"Overfull \\hbox \(([\d.]+)pt too wide\)", log)]
    # 3 pt: Fig. 8b's panel is 2.9 pt wider than its subfigure, in the journal build too.
    if any(o > 3.0 for o in over):
        problems.append(f"overfull lines: {sorted(over, reverse=True)[:5]} pt too wide")
    blg = (work / f"{NAME}.blg").read_text(encoding="latin-1")
    if re.search(r"^Warning--|error message", blg, flags=re.M):
        problems.append("BibTeX warnings; see " + str(work / f"{NAME}.blg"))
    if problems:
        die("problems in the build:\n  " + "\n  ".join(problems[:12]))

    # Numbering: the SI cites main-text figures, tables and sections by number.
    ours = set(re.findall(r"\\label\{([^}]*)\}", tex))
    journal = {k: v for k, v in labels(PAPER / "main.aux").items() if k in ours}
    here = labels(work / f"{NAME}.aux")
    diff = [f"{k}: journal {journal[k]}, ChemRxiv {here[k]}"
            for k in journal if k in here and here[k] != journal[k]]
    missing = [k for k in journal if k not in here]
    if diff or missing:
        die("numbering differs from the journal build:\n  " + "\n  ".join(diff + missing))

    pdf = work / f"{NAME}.pdf"
    text = subprocess.run(["pdftotext", str(pdf), "-"], capture_output=True, text=True).stdout
    for bad in ("Journal Name", "00.0000", "[vol.]", "[year]"):
        if bad in text:
            die(f"journal placeholder {bad!r} in the PDF")
    imgs = subprocess.run(["pdfimages", "-list", str(pdf)], capture_output=True, text=True).stdout
    low, n = [], 0
    for line in imgs.splitlines()[2:]:
        f = line.split()
        if len(f) >= 14 and f[2] == "image":
            n += 1
            if min(float(f[12]), float(f[13])) < MIN_PPI:
                low.append(f"page {f[0]} image {f[1]}: {f[12]} x {f[13]} ppi")
    if low:
        die(f"images below {MIN_PPI} ppi as placed:\n  " + "\n  ".join(low))
    for p in (pdf, PAPER / "si.pdf"):
        t3 = type3_fonts(p)
        if t3:
            die(f"Type 3 (bitmap or unscalable) fonts in {p.name}: {', '.join(t3)}. Install "
                "cm-super for the EC fonts, and give matplotlib pdf.fonttype 42")
    ppi = sorted(min(float(l.split()[12]), float(l.split()[13])) for l in imgs.splitlines()[2:]
                 if len(l.split()) >= 14 and l.split()[2] == "image")

    shutil.copy(pdf, OUT_PDF)
    OUT_TEX.write_text(tex, encoding="utf-8")
    shutil.copy(PAPER / "si.pdf", OUT_SI)
    lines = ["# SHA-256 of the inputs and outputs of the ChemRxiv build (make_chemrxiv.py).",
             "# make_chemrxiv.py --check fails if any of these files has changed since."]
    lines += [f"{h}  {p}" for p, h in stamp_inputs(main)]
    lines += [f"{sha(p)}  {rel(p)}" for p in (OUT_TEX, OUT_PDF, OUT_SI)]
    STAMP.write_text("\n".join(lines) + "\n")
    pages = re.search(r"Pages:\s+(\d+)", subprocess.run(
        ["pdfinfo", str(OUT_PDF)], capture_output=True, text=True).stdout).group(1)
    print(f"{rel(OUT_PDF)}: {pages} pages, {OUT_PDF.stat().st_size / 1e6:.1f} MB; "
          f"{n} images, lowest {ppi[0] if ppi else '-'} ppi as placed; "
          f"{len(journal)} labels numbered as in the journal build; SI copied from paper/si.pdf")
    shutil.rmtree(work, ignore_errors=True)


if __name__ == "__main__":
    if sys.argv[1:] == ["--check"]:
        check()
    elif sys.argv[1:]:
        die("usage: make_chemrxiv.py [--check]")
    else:
        build()
