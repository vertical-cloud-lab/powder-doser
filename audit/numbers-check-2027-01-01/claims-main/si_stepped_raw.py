"""Recompute the SI stepped-tilt table (tbl:steppedsupp) from the per-trial balance CSVs.

Run from repo root: python audit/numbers-check-2027-01-01/claims-main/si_stepped_raw.py
Reads data/stepped-tilt-trials/*/*/launch*/trial_*.csv only (not the trials_summary.csv files).
Final mass = last logged mass_g (tared) of the trial; end stage = last of bulk/fine/tap with rows.
Writes audit/numbers-check-2027-01-01/claims-main/si_stepped_raw.csv
"""
import glob, pathlib, re
import pandas as pd, numpy as np
OUT = pathlib.Path('audit/numbers-check-2027-01-01/claims-main/si_stepped_raw.csv')
TARGET = {'salt': 1.0, 'sodium-sulfate': 1.5, 'barium-chloride': 1.5, 'alsi10mg': 2.0,
          'calcium-lactate': 2.0, 'xanthan-gum': 2.0}
rows = []
for f in sorted(glob.glob('data/stepped-tilt-trials/*/*/launch*/trial_*.csv')):
    p = f.split('/')
    powder, run, launch = p[2], p[3], p[4]
    d = pd.read_csv(f)
    stages = [s for s in ('bulk', 'fine', 'tap') if (d.stage == s).any()]
    tgt = TARGET[powder]
    if 'salt' in run and '50-30deg' not in run and 'old-auger-80rpm' not in run:
        pass
    final = d.mass_g.iloc[-1]
    active = d[d.stage.isin(['bulk', 'fine', 'tap'])]
    t_start = active.t_s.min() if len(active) else np.nan
    # time from first actuated frame to the first 'post' frame
    post = d[d.stage == 'post']
    t_end = post.t_s.min() if len(post) else d.t_s.max()
    rows.append(dict(powder=powder, run=run, launch=launch, trial=int(d.trial.iloc[0]), target_g=tgt,
                     final_g=final, err_mg=round((final - tgt) * 1000, 1),
                     end_stage=stages[-1] if stages else 'none', stages='/'.join(stages),
                     dur_s=round(t_end - t_start, 1) if len(active) else np.nan,
                     events=';'.join(str(e) for e in d.events.dropna().unique())[:200]))
df = pd.DataFrame(rows)
df['final_run'] = ~df.run.str.contains('salt') | df.run.str.contains('old-auger-80rpm')
df.loc[df.run.str.contains('why-stalls'), 'final_run'] = False
df['dose'] = df.err_mg >= -5.0   # reached (or passed) the target band; stalled trials end far short
df.to_csv(OUT, index=False)
fin = df[df.final_run]
print('final-settings trials by powder:')
g = fin.groupby('powder').agg(trials=('trial', 'size'), doses=('dose', 'sum'))
for ph in ('bulk', 'fine', 'tap'):
    g['end_' + ph] = fin[fin.dose].groupby('powder').end_stage.apply(lambda s: (s == ph).sum())
g['within5pct'] = fin[fin.dose].assign(ok=lambda x: x.err_mg.abs() <= 50 * x.target_g).groupby('powder').ok.sum()
g['within1mg'] = fin[fin.dose].assign(ok=lambda x: x.err_mg.abs() <= 1.0).groupby('powder').ok.sum()
g['median_err'] = fin[fin.dose].groupby('powder').err_mg.median()
print(g.fillna(0).to_string()); print('totals', g[['trials', 'doses']].sum().to_dict())
print('\nnon-dose final trials:'); print(fin[~fin.dose][['powder', 'launch', 'trial', 'err_mg', 'stages', 'events']].to_string())
dev = df[~df.final_run]
print('\ndevelopment trials (salt):', len(dev), 'completed (err>=-5 mg):', int(dev.dose.sum()))
print(dev.groupby('run').agg(n=('trial', 'size'), doses=('dose', 'sum'), min_err=('err_mg', 'min'), max_err=('err_mg', 'max')).to_string())
fd = fin[fin.dose]
print('\nfine-ended doses above target:', int((fd[fd.end_stage == 'fine'].err_mg > 0).sum()), 'of', int((fd.end_stage == 'fine').sum()),
      '; below:', list(fd[(fd.end_stage == 'fine') & (fd.err_mg <= 0)].err_mg))
s = fd[fd.powder == 'salt']
print('salt doses', len(s), 'within 5%:', int((s.err_mg.abs() <= 50).sum()), 'median duration (first actuated frame to post) s:', s.dur_s.median())
a = fd[fd.powder == 'alsi10mg']
print('AlSi tap-ended', int((a.end_stage == 'tap').sum()), 'of which within 1 mg', int(((a.end_stage == 'tap') & (a.err_mg.abs() <= 1)).sum()))
