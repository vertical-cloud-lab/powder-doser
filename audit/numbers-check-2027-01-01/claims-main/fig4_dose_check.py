"""Fig. 4a check: the GitHub request/reply times and the 8 g AlSi10Mg dose.
Run from the repo root:
    python audit/numbers-check-2027-01-01/claims-main/fig4_dose_check.py
Inputs: the two comment JSONs saved in this folder (fetched read-only with
  GH_TOKEN=$DEFAULT_WORKFLOW_TOKEN gh api repos/vertical-cloud-lab/powder-doser/issues/comments/<id>)
and the dose's own trial record, which is NOT in main/the v1.0.0 release: it exists only on branch
claude/issue-164-20260922-1928 (commit 77b00e0), read here with `git show` (read-only)."""
import json, os, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
req = json.load(open(os.path.join(HERE, 'gh_comment_5900407034.json')))
rep = json.load(open(os.path.join(HERE, 'gh_comment_5900419828.json')))
print('request :', req['created_at'], req['user']['login'], req['html_url'])
print('          ', req['body'][:160].replace('\n', ' '))
print('reply   : created', rep['created_at'], 'last updated', rep['updated_at'], rep['user']['login'])
print('          ', rep['body'].split('\n')[2][:120])
p = 'data/opt/production-alsi10mg/zero/trial_64714f7c-c9ed-4ebe-887f-87a7e9bc16b0.json'
try:
    j = json.loads(subprocess.run(['git', 'show', '77b00e0:' + p], capture_output=True, text=True, check=True).stdout)
    o = j['outcomes']
    print('trial   :', j['started_utc'], '->', j['ended_utc'], '| target', j['target_g'], 'g | final',
          o['settled_final_g'], 'g | error', o['error_mg'], 'mg | t_total', o['t_total_s'], 's')
    print('params  :', {k: j['parameters_executed'].get(k) if isinstance(j.get('parameters_executed'), dict) else None
                        for k in ('bulk_tilt_deg', 'trickle_tilt_deg', 'tap_tilt_deg', 'bulk_rpm')})
except Exception as e:  # branch object not fetched
    print('could not read the trial record from commit 77b00e0:', e)
r = subprocess.run(['git', 'ls-tree', '-r', '--name-only', 'c51837e', 'data/opt'], capture_output=True, text=True).stdout
print('dose record present at c51837e (main):', 'production-alsi10mg' in r)
