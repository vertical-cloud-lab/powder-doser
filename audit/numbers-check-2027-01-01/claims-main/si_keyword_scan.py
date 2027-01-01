"""List si.tex lines (and \\input tables) containing part-B trigger words.

Run from repo root: python audit/numbers-check-2027-01-01/claims-main/si_keyword_scan.py
Writes audit/numbers-check-2027-01-01/claims-main/si_keyword_hits.txt
"""
import re, pathlib
ROOT = pathlib.Path('.')
OUT = ROOT / 'audit/numbers-check-2027-01-01/claims-main/si_keyword_hits.txt'
words = [r'every', r'all', r'none', r'no', r'never', r'always', r'only', r'first', r'most',
         r'least', r'best', r'worst', r'consistently', r'reliably', r'because', r'due to',
         r'since', r'caused?', r'so', r'as a result', r'driven by', r'more than', r'less than',
         r'faster', r'slower', r'better', r'worse', r'therefore']
pat = re.compile(r'\b(' + '|'.join(words) + r')\b', re.I)
files = [ROOT / 'paper/si.tex'] + sorted((ROOT / 'paper/figures/data').glob('*.tex'))
lines_out = []
for f in files:
    for i, line in enumerate(f.read_text().splitlines(), 1):
        if line.lstrip().startswith('%'):
            continue
        hits = sorted({m.group(1).lower() for m in pat.finditer(line)})
        if hits:
            lines_out.append(f"{f}:{i}: [{','.join(hits)}] {line.strip()[:220]}")
OUT.write_text('\n'.join(lines_out) + '\n')
print(len(lines_out), 'hits ->', OUT)
