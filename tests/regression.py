"""GeoMeasure release checks using only the selected Oso run."""
from pilot import *
import math
from audit import PAIR,HASH
p=safe('runs/'+PAIR)
verify(p)
result=json.loads((p/'summary.json').read_text())
assert result['interval95_m3'] is None
with rio.open(p/'difference.tif') as r:
    d=r.read(1,window=((80,96),(96,112)))
    assert d.shape==(16,16) and np.isfinite(d).all() and not (d==D).any()
    assert r.index(*r.xy(80,96))==(80,96)
b=budget(d)
assert b['cut_m3']>20 and b['fill_m3']>20 and abs(b['net_m3'])<.003*b['gross_m3']
assert math.isclose(b['gross_m3'],math.fsum(abs(float(v)) for v in d.flat)/4)
print('PASS retained both signs in exploratory near-zero-net window',b)
for mask in (d[:0,:],d[~np.isfinite(d)]):
    try:budget(mask)
    except ValueError:pass
    else:raise AssertionError('no common observations')
print('PASS zero-support rejection')
trial=safe('reports/registration-abb873dfe8af')
audit=json.loads((trial/'audit.json').read_text())
assert tuple(audit['source_sha256'])==HASH and audit['code']==sha(safe('src/audit.py'))
for file,h in audit['files'].items():assert sha(trial/file)==h
with (trial/'patches.csv').open() as f:patches=list(csv.DictReader(f))
fit=[r for r in patches if r['split']=='fit']
held=[r for r in patches if r['split']=='holdout']
assert (len(fit),len(held))==(22,39)
for row in patches:
    x=float(row['x_m']);y=float(row['y_m'])
    assert x<585528-9 or x>585784+9 or y<5348051-9 or y>5348307+9
for left in fit:
    for right in held:
        assert abs(float(left['x_m'])-float(right['x_m']))>=32
before,after=[math.sqrt(math.fsum(float(r[k]) for r in held)/len(held)) for k in ('raw_mse_m2','trial_mse_m2')]
assert math.isclose(before,audit['held_rmse_before_m']) and math.isclose(after,audit['held_rmse_after_m'])
assert after>before and not audit['applied']
assert json.loads((p/'alignment.json').read_text())['registration']=='unverified'
print('PASS rejected holdout trial',before,after)
with (trial/'sections.csv').open() as f:profiles=list(csv.DictReader(f))
assert len(profiles)==512 and sum(int(r['valid_cells']) for r in profiles)==result['valid_cells']
for k in ['cut_m3','fill_m3']:
    assert abs(math.fsum(float(r[k]) for r in profiles)-result[k])<.0001
print('PASS source-integrated section totals')
assert not safe('data/raw/overview.xml').exists()
print('PASS no quarantined overview in active inputs')
