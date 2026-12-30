"""The ChemRxiv preprint in paper/chemrxiv/ is built from paper/main.tex and paper/si.pdf.

make_chemrxiv.py --check compares the SHA-256 of every source with the ones recorded at the
last build (paper/chemrxiv/SOURCES.sha256), and the title and abstract in
CHEMRXIV-SUBMISSION.md with main.tex's. This test fails until the ChemRxiv version is rebuilt
after a change to the paper: python3 paper/chemrxiv/make_chemrxiv.py
"""
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]


def test_chemrxiv_version_matches_the_paper():
    r = subprocess.run([sys.executable, str(REPO / "paper" / "chemrxiv" / "make_chemrxiv.py"),
                        "--check"], capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr
