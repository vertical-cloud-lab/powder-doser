"""Where the AI session logs are is said once, in paper/ai_session_logs.tex (\\sessionlogs).

main.tex, si.tex and the cover letter print the macro; README.md, .zenodo.json, the release
notes and the two submission guides keep a copy between <!-- session-logs --> markers.
sync_session_logs.py --check fails if a copy differs from the macro, or a LaTeX file stops
reading or printing it. After editing the macro (for example to add a Zenodo DOI), run
python3 paper/submission/sync_session_logs.py and rebuild the PDFs.
"""
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]


def test_session_logs_phrase_is_the_same_everywhere():
    r = subprocess.run([sys.executable, str(REPO / "paper" / "submission" / "sync_session_logs.py"),
                        "--check"], capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr
