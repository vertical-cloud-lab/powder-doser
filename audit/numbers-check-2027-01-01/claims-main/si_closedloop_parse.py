"""Parse closed-loop doses (protocols G/H) straight from data/battery/*/raw_serial_*.log.

Run from repo root:
  python audit/numbers-check-2027-01-01/claims-main/si_closedloop_parse.py
Writes audit/numbers-check-2027-01-01/claims-main/si_raw_doses.csv (one row per DOSE line,
with per-phase timings/readings parsed from the same log) and prints the SI checks.
Only the dose_valid / round flags are joined from paper/figures/data/doses_all.csv
(run_id + dose_seq), because "valid" is the paper's screening decision.
"""
import re, glob, json, pathlib, statistics as st
import numpy as np, pandas as pd

OUTDIR = pathlib.Path('audit/numbers-check-2027-01-01/claims-main')
num = r'([-+]?\d+\.?\d*)'
re_start = re.compile(r'^\[dose\] three-phase dose to ' + num + ' g')
re_cycle = re.compile(r'^\[phase (\d) (\w+)\] (?:cycle|poll) \d+[^:]*: mass ' + num + r' / .*?' + num + r' g this (?:cycle|poll)\), elapsed ' + num + ' s')
re_settled = re.compile(r'^\[phase 1 bulk\] settled: mass ' + num + r' .*elapsed ' + num + ' s')
re_pend = re.compile(r"^=== phase \d/3 '(\w+)' end .*mass " + num + r" / .*elapsed " + num + ' s')
re_pstart = re.compile(r"^=== phase \d/3 '(\w+)' start")
re_skip = re.compile(r"^=== phase \d/3 '(\w+)' skipped")
re_tared = re.compile(r'^\[dose\] tared: baseline ' + num)

rows = []
for f in sorted(glob.glob('data/battery/*/raw_serial_*.log')):
    run_id = f.split('/')[2]
    cur = None
    seq = 0
    for line in open(f, errors='replace'):
        line = line.rstrip('\n')
        m = re_start.match(line)
        if m:
            cur = dict(run_id=run_id, target_g=float(m.group(1)), readings=[], phases_run=[],
                       phase_end={}, skipped=[])
            continue
        if cur is None:
            continue
        m = re_cycle.match(line)
        if m:
            cur['readings'].append((m.group(2), float(m.group(3)), float(m.group(4)), float(m.group(5))))
            continue
        m = re_settled.match(line)
        if m:
            cur['readings'].append(('bulk-settled', float(m.group(1)), None, float(m.group(2))))
            continue
        m = re_pstart.match(line)
        if m:
            cur['phases_run'].append(m.group(1)); continue
        m = re_skip.match(line)
        if m:
            cur['skipped'].append(m.group(1)); continue
        m = re_pend.match(line)
        if m:
            cur['phase_end'][m.group(1)] = (float(m.group(2)), float(m.group(3))); continue
        if line.startswith('DOSE,'):
            p = line.split(',')
            cur.update(dose_seq=seq, dose_n=int(p[1]), delivered_g=float(p[3]), status=p[5],
                       time_s=float(p[6]), auger_rev=float(p[7]))
            rows.append(cur)
            seq += 1
            cur = None

df = pd.DataFrame(rows)
ref = pd.read_csv('paper/figures/data/doses_all.csv')
df = df.merge(ref[['run_id', 'dose_seq', 'round', 'powder_id', 'dose_valid', 'read_path', 'location']],
              on=['run_id', 'dose_seq'], how='left')
df['target_mg'] = df.target_g * 1000
df['delivered_mg'] = df.delivered_g * 1000
df['err_mg'] = df.delivered_mg - df.target_mg
lim = np.where(df.target_mg < 100, 0.10, 0.05) * df.target_mg
df['pass'] = df.err_mg.abs() <= lim + 1e-9

# last step = final mass minus the previous logged reading (or tare 0)
def last_step(r):
    ms = [x[1] for x in r['readings']]
    if not ms:
        return np.nan
    prev = ms[-2] if len(ms) >= 2 else 0.0
    return (ms[-1] - prev) * 1000
df['last_step_mg'] = df.apply(last_step, axis=1)

def tap_frac(r):
    if 'tap' not in r['phases_run']:
        return 0.0
    # tap phase starts at the end of the last phase before it
    prev_end = None
    for ph in ('fine', 'bulk'):
        if ph in r['phase_end']:
            prev_end = r['phase_end'][ph][1]; break
    if prev_end is None:
        prev_end = 0.0
    return max(0.0, (r['time_s'] - prev_end) / r['time_s']) if r['time_s'] else np.nan
df['tap_frac'] = df.apply(tap_frac, axis=1)

def tap_diffs(r):
    t = [x[1] for x in r['readings'] if x[0] == 'tap']
    return list(np.diff(t) * 1000)
df['tap_diffs'] = df.apply(tap_diffs, axis=1)

FREE = {'alsi10mg', 'silicon-110-200', 'sodium-sulfate', 'calcium-lactate', 'barium-chloride', 'xanthan-gum', 'salt'}
SLOW = {'carboxymethyl-cellulose', 'white-rice-flour', 'sodium-alginate'}
v = df[df.dose_valid == True]
print('valid doses parsed from raw logs:', len(v), 'by target:', v.target_mg.value_counts().to_dict())

print('\n--- SI 757: last step of 50 mg doses, free-flowing powders (valid)')
s = v[(v.target_mg == 50) & v.powder_id.isin(FREE)]
print(s[['run_id', 'dose_n', 'delivered_mg', 'last_step_mg', 'pass']].to_string())
print('median', s.last_step_mg.median(), 'range', s.last_step_mg.min(), s.last_step_mg.max(), 'n', len(s))
print('--- SI 759: last step on slow powders (valid), 50 mg / 200 mg / all small')
for tg in (50, 200):
    s2 = v[(v.target_mg == tg) & v.powder_id.isin(SLOW)]
    print(tg, 'max last step', round(s2.last_step_mg.max(), 1), 'n', len(s2), 'errors', list(s2.err_mg.round(1)))

print('\n--- SI 752-754: tap-phase share of time, valid passing doses')
for tg in (50, 200, 1000):
    s3 = v[(v.target_mg == tg) & v['pass']]
    print(tg, 'n', len(s3), 'median tap share %', round(100 * s3.tap_frac.median(), 1),
          'median time s', s3.time_s.median())

print('\n--- SI dose-trace caption: AlSi10Mg 0910 doses (a) 50 mg and (b) 200 mg, median-time of three')
a = df[(df.run_id == '20260910T194447Z_alsi10mg')]
for tg in (50, 200, 1000):
    t = a[a.target_mg == tg].sort_values('time_s')
    med = t.iloc[1]
    print(tg, 'median-time dose_n', med.dose_n, 'time', med.time_s, 'readings:',
          [(x[0], round(x[1] * 1000, 1)) for x in med.readings][:6], '...')
    if tg == 200:
        taps = [x[1] * 1000 for x in med.readings if x[0] == 'tap']
        inband = [i for i, m in enumerate(taps) if abs(m - 200) <= 5]
        print('   tap readings min/max', round(min(taps), 1), round(max(taps), 1), 'n', len(taps),
              'first in-band index', inband[:1], 'last index', len(taps) - 1)

print('\n--- SI 685-687: robust SD (1.4826*MAD) of consecutive tap-phase reading changes, per run')
out = []
for run, g in df.groupby('run_id'):
    d = [x for l in g.tap_diffs for x in l]
    if len(d) < 3:
        continue
    d = np.array(d)
    rsd = 1.4826 * np.median(np.abs(d - np.median(d)))
    out.append((run, g['round'].iloc[0], sorted(set(g.target_mg)), len(d), round(rsd, 2),
                bool(g.dose_valid.any())))
for o in out:
    print(o)
pd.DataFrame(out, columns=['run_id', 'round', 'targets', 'n_diffs', 'robust_sd_mg', 'any_valid']).to_csv(
    OUTDIR / 'si_noise_after_actuation.csv', index=False)

df.drop(columns=['readings', 'tap_diffs']).to_csv(OUTDIR / 'si_raw_doses.csv', index=False)
