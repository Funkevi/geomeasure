from pilot import *
import re
base=safe('dist/windows')
for row in (base/'SHA256SUMS.txt').read_text().splitlines():
    h,name=row.split('  ')
    assert sha(base/name)==h.lower(),name
    print('SHA256 OK',name)
pkg=base/'TerraMetricsAI'
assert sha(pkg/'TerraMetricsAI.exe')==sha(safe('installed/TerraMetricsAI.exe'))
for name in ['web/index.html','src/app.py','src/pilot.py','src/reviews.py','src/audit.py','src/scheme.py']:
    assert sha(pkg/name)==sha(safe(name))==sha(safe('installed/'+name))
print('Installed and portable application sources match')
with zipfile.ZipFile(base/'GeoMeasure-0.2.1-portable.zip') as archive:
    contents=archive.namelist()
    expected={f'TerraMetricsAI/{n.replace(chr(92),"/")}':h.lower() for h,n in (r.split('  ') for r in (pkg/'files.sha256').read_text().splitlines())}
    expected['TerraMetricsAI/files.sha256']=sha(pkg/'files.sha256')
    assert sorted(contents)==sorted(expected)
    for n,h in expected.items():
        assert '..' not in n.split('/') and not n.startswith('/')
        with archive.open(n) as stream:assert hashlib.file_digest(stream,'sha256').hexdigest()==h
    print('Verified ZIP entries',len(contents))
for p in safe('runtime').glob('*.html'):
    if '<title>GeoMeasure</title>' in p.read_text(encoding='utf8')[:500]:print('GeoMeasure HTML',p.name)
print('Project size bytes',sum(p.stat().st_size for p in ROOT.rglob('*') if p.is_file()))
