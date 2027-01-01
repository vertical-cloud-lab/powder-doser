"""Misc SI claim checks from raw battery records (protocol A spread, protocol C CV, prompts,
zero-revolution 50 mg doses, max tilt). Run from repo root:
  python audit/numbers-check-2027-01-01/claims-main/si_misc_checks.py
Prints results only (no files written).
"""
import glob, json, re
import numpy as np, pandas as pd

runs = sorted(d for d in glob.glob('data/battery/2026*') if glob.glob(d + '/trials_*.csv'))
print('--- SI 660-663: protocol A spread (max-min of 8 readings), round 1')
for d in runs:
    rid = d.split('/')[-1]
    if rid[:8] > '20260821':
        continue
    t = pd.read_csv(glob.glob(d + '/trials_*.csv')[0])
    a = t[t.block == 'A']
    if len(a) == 0:
        print(rid, 'no protocol A'); continue
    sp = (a.after_g.max() - a.after_g.min()) * 1000
    print(f'{rid:45s} n={len(a)} spread={sp:.1f} mg')

print('\n--- SI 648: protocol C CV at servo 45 (tube 22.5 deg), all runs')
for d in runs:
    rid = d.split('/')[-1]
    t = pd.read_csv(glob.glob(d + '/trials_*.csv')[0])
    c = t[(t.block == 'C') & (t.tilt_deg == 45)]
    if len(c) < 3:
        continue
    x = c.delta_g.values * 1000
    print(f'{rid:45s} n={len(x)} mean={x.mean():7.1f} mg  CV={100 * x.std(ddof=1) / x.mean():6.1f}%')

print('\n--- SI 729 / operator table: empty-the-cup prompts vs closed-loop doses in raw logs')
tot_dose = tot_req = 0
for f in sorted(glob.glob('data/battery/*/raw_serial_*.log')):
    L = open(f, errors='replace').read().split('\n')
    nd = sum(l.startswith('DOSE,') for l in L)
    # a request precedes a dose if it is the last PROMPT before the '[dose] three-phase' line
    req = 0
    last_prompt = None
    for l in L:
        if l.startswith('PROMPT'):
            last_prompt = l
        if l.startswith('[dose] three-phase dose'):
            if last_prompt and re.search(r'empty', last_prompt, re.I):
                req += 1
            last_prompt = None
    tot_dose += nd; tot_req += req
    if nd:
        print(f.split('/')[2], 'doses', nd, 'preceded by empty-cup request', req)
print('raw-log totals: doses', tot_dose, 'requests', tot_req)
for d in ['data/battery/20260804T224937Z_brown-rice-flour', 'data/battery/20260805T185305Z_brown-rice-flour',
          'data/battery/20260821T151337Z_alsi10mg']:
    ds = glob.glob(d + '/doses_*.csv')
    n = len(pd.read_csv(ds[0])) if ds else 0
    print('no raw log:', d.split('/')[-1], 'doses in doses_*.csv:', n)

print('\n--- SI 746-748: 50 mg doses with 0 logged auger revolutions')
for f, k in [('data/battery/20260909T225206Z_calcium-lactate/raw_serial_calcium-lactate.log', 'DOSE,2,0.0500'),
             ('data/battery/20260915T025556Z_silicon-110-200/raw_serial_silicon-110-200.log', 'DOSE,2,0.0500')]:
    L = open(f).read().split('\n')
    j = [i for i, l in enumerate(L) if l.startswith(k)][0]
    i = max(i for i in range(j) if L[i].startswith('[dose] three-phase'))
    print(f.split('/')[2]); print('\n'.join('   ' + l[:160] for l in L[i:j + 1]))

print('\n--- SI 1006-1008: tilt settings in battery trials/polls (servo units)')
tilts = set()
for d in runs:
    for fn in glob.glob(d + '/trials_*.csv') + glob.glob(d + '/polls_*.csv'):
        tilts |= set(pd.read_csv(fn).tilt_deg.dropna().unique())
print(sorted(tilts))
