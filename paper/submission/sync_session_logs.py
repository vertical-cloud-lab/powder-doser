#!/usr/bin/env python3
"""Copy the session-logs phrase from paper/ai_session_logs.tex into the non-LaTeX files.

Where the AI session logs are is said in one place, the \\sessionlogs macro in
paper/ai_session_logs.tex, which main.tex, si.tex and the cover letter read. Markdown and JSON
files cannot read a LaTeX macro, so each keeps a copy of the phrase between markers,

    <!-- session-logs -->supplied with the article as ...<!-- /session-logs -->

which this script rewrites from the macro (in Markdown: \\texttt{x} as `x`; in .zenodo.json's
HTML description: plain text). The markers are HTML comments, hidden when the Markdown or the
Zenodo description is rendered. To add a Zenodo DOI later, edit the macro, run this script,
and rebuild the PDFs.

    python3 paper/submission/sync_session_logs.py           # rewrite the copies
    python3 paper/submission/sync_session_logs.py --check   # exit 1 if a copy differs

scripts/tests/test_session_logs_phrase.py runs the check. It also fails if main.tex, si.tex
or the cover letter stops reading the definition, or no longer prints \\sessionlogs.
"""
import json
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
PAPER = REPO / "paper"
DEFINITION = PAPER / "ai_session_logs.tex"
# Copies in files that cannot read the macro: (path, format).
COPIES = [
    (REPO / "README.md", "md"),
    (REPO / ".zenodo.json", "html"),
    (PAPER / "submission" / "RELEASE-v1.0.0.md", "md"),
    (PAPER / "submission" / "DD-SUBMISSION.md", "md"),
    (PAPER / "chemrxiv" / "CHEMRXIV-SUBMISSION.md", "md"),
]
# LaTeX files that print the macro: (path, how it reads the definition).
USERS = [
    (PAPER / "main.tex", r"\input{ai_session_logs}"),
    (PAPER / "si.tex", r"\input{ai_session_logs}"),
    (PAPER / "cover_letter" / "cover_letter.tex", r"\input{ai_session_logs}"),
]
SPAN = re.compile(r"(<!-- session-logs -->)(.*?)(<!-- /session-logs -->)")


def die(msg):
    sys.exit(f"sync_session_logs: {msg}")


def phrase():
    """The macro's replacement text, from its one \\newcommand line."""
    lines = [l for l in DEFINITION.read_text(encoding="utf-8").splitlines()
             if l.startswith(r"\newcommand{\sessionlogs}{")]
    if len(lines) != 1:
        die(f"expected one \\newcommand{{\\sessionlogs}} line in {DEFINITION.name}")
    body = lines[0][len(r"\newcommand{\sessionlogs}{"):].rstrip()
    if not body.endswith("}"):
        die("the \\sessionlogs definition must end on its own line with '}'")
    body = body[:-1]
    depth = 0
    for c in body:
        depth += {"{": 1, "}": -1}.get(c, 0)
        if depth < 0:
            break
    if depth != 0:
        die("unbalanced braces in the \\sessionlogs definition")
    return body


def render(tex, fmt):
    """The phrase in Markdown ("md") or HTML ("html"); stops on TeX it does not know."""
    s = re.sub(r"\\allowbreak\s*", "", tex)
    if fmt == "md":
        s = re.sub(r"\\href\{([^}]*)\}\{([^}]*)\}", r"[\2](\1)", s)
        s = re.sub(r"\\url\{([^}]*)\}", r"<\1>", s)
        s = re.sub(r"\\texttt\{([^}]*)\}", r"`\1`", s)
    else:
        s = re.sub(r"\\href\{([^}]*)\}\{([^}]*)\}", r'<a href="\1">\2</a>', s)
        s = re.sub(r"\\url\{([^}]*)\}", r'<a href="\1">\1</a>', s)
        s = re.sub(r"\\texttt\{([^}]*)\}", r"\1", s)
    s = s.replace("---", "\u2014").replace("--", "\u2013").replace("~", " ")
    s = s.replace(r"\_", "_").replace(r"\%", "%").replace(r"\&", "&")
    if re.search(r"[\\{}]", s):
        die(f"cannot render {tex!r} as {fmt}: add the TeX command to render()")
    return s


def synced(path, fmt, text):
    """The file's text with every marked copy replaced by the current phrase."""
    new = render(phrase(), fmt)
    if fmt == "html":  # inside a JSON string
        new = json.dumps(new, ensure_ascii=False)[1:-1]
    out, n = SPAN.subn(lambda m: m.group(1) + new + m.group(3), text)
    if n == 0:
        die(f"no <!-- session-logs --> marker in {path.relative_to(REPO)}")
    if fmt == "html":
        json.loads(out)  # still valid JSON
    return out


def main():
    check = "--check" in sys.argv[1:]
    stale = []
    for path, how in USERS:
        tex = path.read_text(encoding="utf-8")
        live = "\n".join(l for l in tex.splitlines() if not l.lstrip().startswith("%"))
        if how not in live:
            stale.append(f"{path.relative_to(REPO)} does not {how}")
        if r"\sessionlogs" not in live.replace(how, ""):
            stale.append(f"{path.relative_to(REPO)} does not print \\sessionlogs")
    for path, fmt in COPIES:
        text = path.read_text(encoding="utf-8")
        new = synced(path, fmt, text)
        if new != text:
            if check:
                stale.append(f"{path.relative_to(REPO)} has an old copy of the phrase")
            else:
                path.write_text(new, encoding="utf-8")
                print(f"updated {path.relative_to(REPO)}")
    if stale:
        die("\n  " + "\n  ".join(stale) + "\nrun: python3 paper/submission/sync_session_logs.py")
    if check:
        print(f"session-logs phrase: {len(COPIES)} copies match {DEFINITION.relative_to(REPO)}")


if __name__ == "__main__":
    main()
