from reviews import review
from pilot import *
import sqlite3
from audit import fit,PAIR
file='.local/temp/'+uuid.uuid4().hex+'.sqlite'
def call(data=None):return review(PAIR,data,file)
assert not call()['rows']
with (safe('runs/'+PAIR)/'section.csv').open() as h:
    line=next(csv.DictReader(h))
item=dict(rev=0,author='GeoMeasure numerical test',section=256,action='save',note='Observed first centre at '+line['x_m']+' m east. Change '+line['change_m']+' m.')
assert call(item)['rows'][0]['note']==item['note']
assert 'error' in call(item)
assert call()['rows'][0]['rev']==1
assert call(dict(item,rev=1,action='undo'))['rows'][0]['action']=='undo'
assert len(call()['rows'])==2
for change in [dict(section=-1),dict(action='undo'),dict(note=''),dict(author=''),dict(extra=True)]:
    try:call({**item,'rev':2,**change})
    except ValueError:pass
    else:raise AssertionError(change)
assert len(call()['rows'])==2
with sqlite3.connect(safe(file)) as src,sqlite3.connect(safe(file+'.backup')) as dest:
    src.backup(dest)
    assert dest.execute('pragma integrity_check').fetchone()[0]=='ok'
assert review(PAIR,db=file+'.backup')==call()
print('Real row saved, reopened, stale write rejected, undo appended, five invalid edits rejected, backup restored')
with safe('reports/registration-abb873dfe8af/patches.csv').open() as f:pts=list(csv.DictReader(f))
try:fit(None,None,[(p['x_m'],p['y_m'],p['split']) for p in pts])
except ValueError:print('Mixed holdout rejected before fitting')
else:raise AssertionError('control leakage')
