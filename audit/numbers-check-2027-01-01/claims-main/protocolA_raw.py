"""Protocol A (balance baseline) spread per first-round run, from the raw serial logs
(CSV,A,... lines: before_g = field 7, after_g = field 8, delta_g = field 9) or, for the three runs
without a raw log, the run's trials CSV. Run from the repo root:
    python audit/numbers-check-2027-01-01/claims-main/protocolA_raw.py
Prints, per run, the max-min of the eight 'after' readings, of the eight 'before' readings, of all
16 readings, and of the eight before->after changes (delta_g)."""
import glob, os
import pandas as pd
rows = []
for d in sorted(glob.glob('data/battery/2026*')):
    rid = os.path.basename(d)
    logs = glob.glob(d + '/raw_serial_*.log')
    b, a, dl = [], [], []
    if logs:
        for line in open(logs[0], errors='replace'):
            if line.startswith('CSV,A,'):
                f = line.split(',')
                b.append(float(f[7])); a.append(float(f[8])); dl.append(float(f[9]))
        src = 'raw serial log'
    else:
        t = glob.glob(d + '/trials_*.csv')
        if not t:
            continue
        x = pd.read_csv(t[0]); x = x[x.block == 'A']
        b, a, dl = list(x.before_g), list(x.after_g), list(x.delta_g)
        src = 'trials CSV (no raw log)'
    if not a:
        continue
    rng = lambda v: round((max(v) - min(v)) * 1000, 1)
    rows.append(dict(run=rid, n=len(a), after_range_mg=rng(a), before_range_mg=rng(b), all16_range_mg=rng(a + b),
                     delta_range_mg=rng(dl), source=src))
R = pd.DataFrame(rows)
print(R.to_string(index=False))
late = R[R.run >= '20260820']
print('from 20 Aug: n runs', len(late), '| max after-range', late.after_range_mg.max(), '| max all-16 range',
      late.all16_range_mg.max(), '| max delta range', late.delta_range_mg.max(),
      '| runs with delta range > 30 mg', int((late.delta_range_mg > 30).sum()),
      '| runs with all-16 range > 30 mg', int((late.all16_range_mg > 30).sum()))
R.to_csv(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'protocolA_raw.csv'), index=False)
