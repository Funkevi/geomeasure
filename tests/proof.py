from pilot import *
import re,struct
p=safe('runs/b418b4fedbd50d12')
verify(p)
rows=list(csv.DictReader((p/'section.csv').open()))
assert len(rows)==512
for i,r in enumerate(rows):
    assert r['survey_pair_id']==p.name
    assert (float(r['x_m']),float(r['y_m']))==T*(i+.5,256.5)
for n in ['earlier','later','difference']:
    with rio.open(p/(n+'.tif')) as src:
        key=n+'_m' if n!='difference' else 'change_m'
        assert np.array_equal(src.read(1)[256],np.array([float(r[key]) for r in rows]))
print('Section verified: 512 centres, 1536 values')
links=0
for doc in [*ROOT.glob('*.md'),*safe('docs').glob('*.md')]:
    if doc.name in ('GITHUB_RELEASE.md','UI_REQUIREMENTS.md','MASTER_PROMPT.md'):continue
    t=doc.read_text(encoding='utf8')
    assert 'StrataTally' not in t and 'Terrain Volume Analyzer' not in t and 'Terrain Cut and Fill Calculator' not in t
    for ref in re.findall(r'\]\(([^)]+)\)',t):
        if ref.startswith('https://'):continue
        file, _, fragment = ref.partition('#')
        target = (doc.parent / file).resolve() if file else doc
        assert target.is_relative_to(ROOT) and target.is_file(),(doc.name,ref)
        if fragment:
            headings = re.findall(r'^#{1,6}\s+(.+)$', target.read_text(encoding='utf8'), re.M)
            anchors = {re.sub(r'[^\w -]', '', h.lower()).replace(' ', '-') for h in headings}
            assert fragment in anchors, (doc.name, ref)
        links+=1
print('Resolved local references',links)
for img in safe('docs/images').glob('*.png'):
    b=img.read_bytes()
    assert b[:8]==b'\x89PNG\r\n\x1a\n'
    i=8
    while i<len(b):
        length=struct.unpack('>I',b[i:i+4])[0]
        assert b[i+4:i+8] not in (b'eXIf',b'iTXt',b'tEXt',b'zTXt')
        i+=length+12
    print(img.name,struct.unpack('>II',b[16:24]))
for asset in json.loads((p/'sources.json').read_text()):
    assert asset['md5'] in safe('docs/DATA.md').read_text(encoding='utf8')
    assert sha(safe(asset['path']))==asset['sha256']
print('Source SHA-256 and documented MD5 match')

