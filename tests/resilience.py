"""Interrupted calculation, second launch, locked or read-only storage and a long install path."""
import json, os, shutil, sqlite3, stat, subprocess, sys, time, uuid
from pathlib import Path
from pilot import ROOT, safe, sha, verify
from reviews import review
from PySide6.QtCore import QLockFile
PAIR = 'b418b4fedbd50d12'
run = safe('runs/' + PAIR); verify(run); before = sha(run / 'manifest.json')
hidden = dict(creationflags=subprocess.CREATE_NO_WINDOW, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
# Force a real recalculation by using a changed copy of the source, so the saved run is never the target.
work = safe('.local/temp/crash-' + uuid.uuid4().hex); shutil.copytree(safe('src'), work / 'src')
with (work / 'src/pilot.py').open('a', encoding='utf8') as f: f.write('\n# crash rehearsal ' + work.name + '\n')
earlier = {p.name for p in safe('runs').iterdir()}
code = f"import sys;sys.path.insert(0,{str(work / 'src')!r});import pilot;print(pilot.pilot())"
def names(): return {p.name for p in safe('runs').iterdir()} - earlier
child = subprocess.Popen([sys.executable, '-B', '-c', code], cwd=ROOT, **hidden)
limit = time.monotonic() + 90
while not names():
    assert child.poll() is None and time.monotonic() < limit, child.stdout.read()
    time.sleep(.01)
child.kill(); child.wait(); left = names()
assert left and all(n.startswith('.partial-') for n in left), left
verify(run); assert sha(run / 'manifest.json') == before
print('PASS crash during calculation kept the saved run and left only an unfinished folder', flush=True)
done = subprocess.run([sys.executable, '-B', '-c', code], cwd=ROOT, timeout=120, **hidden)
made = names() - left; assert done.returncode == 0 and len(made) == 1, done.stdout
fresh = safe('runs/' + made.pop()); verify(fresh)
assert (fresh / 'volume_budget.csv').read_text().split('\n')[1].split(',')[1:] == (run / 'volume_budget.csv').read_text().split('\n')[1].split(',')[1:]
print('PASS retry after the crash reproduced the same volumes', flush=True)
for name in names(): shutil.rmtree(safe('runs/' + name))
shutil.rmtree(work)
lock = QLockFile(str(safe('runtime/desktop.lock'))); assert lock.tryLock(0), 'Close GeoMeasure first'
try:
    r = subprocess.run([sys.executable, '-B', 'src/app.py', '--test'], cwd=ROOT, timeout=60, env=dict(os.environ, QT_QPA_PLATFORM='offscreen'), **hidden)
    assert r.returncode == 8 and b'already running' in r.stdout, r.stdout
finally: lock.unlock()
print('PASS second launch refused with a clear message', flush=True)
db = '.local/temp/' + uuid.uuid4().hex + '.sqlite'
edit = dict(rev=0, section=210, author='Storage check', note='Real row, isolated store', action='save')
assert len(review(PAIR, edit, db)['rows']) == 1
other = sqlite3.connect(safe(db), isolation_level=None); other.execute('BEGIN EXCLUSIVE')
try: review(PAIR, dict(edit, rev=1), db); raise AssertionError('lock ignored')
except sqlite3.OperationalError: pass
other.execute('ROLLBACK'); other.close()
os.chmod(safe(db), stat.S_IREAD)
try: review(PAIR, dict(edit, rev=1), db); raise AssertionError('read-only ignored')
except sqlite3.OperationalError: pass
os.chmod(safe(db), stat.S_IWRITE)
assert len(review(PAIR, dict(edit, rev=1), db)['rows']) == 2
safe(db).unlink()
print('PASS locked and read-only storage refused, first note kept, retry saved once', flush=True)
shots = {p: p.read_bytes() for p in safe('docs/images').glob('*.png')}
prefix = '\\\\?\\'
long = ROOT / '.local/temp' / ('GeoMeasure long folder name ' + 'x' * 70)
try:
    shutil.copytree(prefix + str(safe('dist/windows/TerraMetricsAI')), prefix + str(long))
    longest = max(len(os.path.join(d, f)) - len(prefix) for d, _, fs in os.walk(prefix + str(long)) for f in fs)
    r = subprocess.run([str(long / 'TerraMetricsAI.exe'), '--test'], cwd=ROOT, timeout=200, creationflags=subprocess.CREATE_NO_WINDOW)
    assert r.returncode == 0, r.returncode
    print('PASS app opened from a long path, longest file', longest, 'characters', flush=True)
finally:
    shutil.rmtree(prefix + str(long), ignore_errors=True)
    for p, data in shots.items():
        if p.read_bytes() != data: p.write_bytes(data)
verify(run); assert sha(run / 'manifest.json') == before
