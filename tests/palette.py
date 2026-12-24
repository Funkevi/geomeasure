from pilot import *
import re
def light(h):
    vals=[int(h[i:i+2],16)/255 for i in [1,3,5]]
    rgb=[x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in vals]
    return sum(w*v for w,v in zip((.2126,.7152,.0722),rgb))
def ratio(a,b):
    x,y=sorted((light(a),light(b)))
    return (y+.05)/(x+.05)
html=safe('web/index.html').read_text(encoding='utf8')
for mode,line in zip(['Light','Dark','Side panel'],[s for s in html.splitlines() if s.startswith((':root{',':root[data-theme=Dark]{','aside{'))]):
    t=dict(re.findall(r'--([\w-]+):(#[0-9A-Fa-f]{6})',line))
    t.setdefault('bg',t['surface'])
    values={}
    for a,b in [('text','bg'),('muted','surface'),('text','ctrl'),('err','warning'),('focus','surface'),('edge','ctrl'),('cut','surface'),('fill','surface')]:
        values[a]=ratio(t[a],t[b])
        assert values[a]>=(3 if a in ('focus','edge') else 4.5),(mode,a,b,values[a])
    values['button']=min(ratio(t['on'],t['accent']),ratio(t['onpick'],t['pick']))
    values['headerFocus']=ratio('#FFFFFF','#1458C8')
    assert values['button']>=4.5 and values['headerFocus']>=3
    print(mode,{k:round(v,2) for k,v in values.items()})
run=safe('runs/b418b4fedbd50d12')
verify(run)
with max(safe('runtime').glob('section-*.csv'),key=lambda p:p.stat().st_mtime).open() as f:
    rows=list(csv.DictReader(f))
assert len(rows)==512 and all(int(r['row'])==210 and r['survey_pair_id']==run.name for r in rows)
for name,column in [('earlier','earlier_m'),('later','later_m'),('difference','change_m')]:
    with rio.open(run/(name+'.tif')) as r:
        values=np.array([float(x[column]) for x in rows])
        assert np.allclose(values,r.read(1)[210],atol=1e-6,rtol=0)
print('Row 210 export matched all 1536 grid values')
