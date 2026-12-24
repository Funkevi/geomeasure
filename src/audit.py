"""Independent numerical check and spatially split registration experiment."""
from pilot import ROOT,safe,sha,save,verify,D,np,rio,csv,json,zipfile,uuid
import math
from pathlib import Path
PAIR='b418b4fedbd50d12'
HASH=('42d2b9df8da01cff27b1b8e1bfda3c9fb42078ee1632603383cfb56b8e8f3753',
      'dcf807a9ab1041f3268d2063f433fda1867f01cc0077911babe68e4f210b9cb4')
# Common 768 m square, centred on the pilot. Never fit on the central window.
def source(index):
    name=('sr530_2014_11_01','sr530_2014_12_01')[index]
    path=safe('data/raw/'+name+'.zip')
    if sha(path)!=HASH[index]:raise ValueError('Source changed')
    with zipfile.ZipFile(path) as z,rio.MemoryFile(z.read(name+'.tif')) as mem,mem.open() as r:
        res=(.5,.25)[index]
        if r.crs.to_epsg()!=26910 or r.res!=(res,res) or r.nodata!=D:raise ValueError('grid')
        y,x=r.index(585272+res/2,5348563-res/2)
        if r.xy(y,x,offset='ul')!=(585272,5348563):raise ValueError('origin')
        n=1536*(index+1)
        a=r.read(1,window=((y,y+n),(x,x+n))).astype('float64')
        if a.shape!=(n,n):raise ValueError('missing bounds')
        a[a==D]=np.nan
        return a

def volume(a,b):
    # Group four December posts in a different arithmetic order. Integrate each
    # east-west row independently, retaining the two signs before summation.
    parts=[]
    for i in range(512):
        j=1024+2*i
        s=b[j,1024:2048]+b[j+1,1024:2048]
        d=(s[::2]+s[1::2])/4-a[i+512,512:1024]
        good=d[np.isfinite(d)]
        parts.append((i,len(good),math.fsum(-v for v in good if v<0)/4,
                      math.fsum(v for v in good if v>0)/4))
    return parts

def candidates(a,b):
    patches=[]
    for y in range(32,1504,64):
        for x in range(32,1504,64):
            if 384<x<1152 and 384<y<1152:continue
            v=a[y-16:y+16,x-16:x+16]
            if not np.isfinite(v).all() or not np.isfinite(b[y-18:y+18,x-18:x+18]).all():continue
            gy,gx=np.gradient(v,.5)
            slope=np.hypot(gx,gy)
            # First-date texture filter only. Not a stable-ground label.
            if np.median(slope)<.04 or np.percentile(slope,95)>.65:continue
            # Withhold alternating 128 m easting bands, skip boundary strips.
            if x%256 not in (96,160):continue
            patches.append((x,y,'holdout' if (x//256)%2 else 'fit',float(np.median(slope))))
    return patches
def residual(a,b,p,dx,dy):
    x,y=p[:2]
    return b[y+dy-16:y+dy+16,x+dx-16:x+dx+16]-a[y-16:y+16,x-16:x+16]
def fit(a,b,training):
    if len(training)<4 or any(p[2]!='fit' for p in training):raise ValueError('invalid fit split')
    trials=[]
    for dy in range(-2,3):
        for dx in range(-2,3):
            r=np.stack([residual(a,b,p,dx,dy) for p in training])
            dz=float(np.median(np.median(r,axis=(1,2))))
            score=float(np.median(np.abs(r-dz)))
            trials.append((score,dx*dx+dy*dy,dx,dy,dz))
    return min(trials)
def metrics(a,b,patches,shift):
    dx,dy,dz=shift
    rows=[]
    for p in patches:
        raw=residual(a,b,p,0,0)
        adjusted=residual(a,b,p,dx,dy)-dz
        rows.append((p[2],585272+p[0]*.5,5348563-p[1]*.5,p[3],
                     float(np.median(raw)),float(np.median(adjusted)),
                     float(np.mean(raw**2)),float(np.mean(adjusted**2))))
    return rows
def main():
    run=safe('runs/'+PAIR)
    verify(run)
    a=source(0)
    native=source(1)
    sections=volume(a,native)
    n=sum(p[1] for p in sections)
    cut=math.fsum(p[2] for p in sections)
    fill=math.fsum(p[3] for p in sections)
    independent=dict(cut_m3=cut,fill_m3=fill,net_m3=fill-cut,gross_m3=fill+cut)
    baseline=json.loads((run/'summary.json').read_text())
    error={k:v-baseline[k] for k,v in independent.items()}
    if n!=baseline['valid_cells'] or max(map(abs,error.values()))>.01:raise ValueError('volume check')
    b=native.reshape(1536,2,1536,2).mean(axis=(1,3))
    pts=candidates(a,b)
    train=[p for p in pts if p[2]=='fit']
    test=[p for p in pts if p[2]=='holdout']
    if len(test)<4 or min(math.dist(p[:2],q[:2]) for p in train for q in test)<64:raise ValueError('split')
    score,_,dx,dy,dz=fit(a,b,train)
    rows=metrics(a,b,pts,(dx,dy,dz))
    held=np.array([p[1:] for p in rows if p[0]=='holdout'])
    xy=held[:,:2]-held[:,:2].mean(axis=0)
    tilt=np.linalg.lstsq(np.column_stack([xy,np.ones(len(xy))]),held[:,4],rcond=None)[0]
    summary=dict(pair=PAIR,source_sha256=HASH,code=sha(Path(__file__)),direct_volume=independent,
        delta_from_pilot_m3=error,valid_cells=n,fit_patches=len(train),held_patches=len(test),
        sample_col_offset_px=dx,sample_row_offset_px=dy,subtract_z_m=dz,fit_median_abs_m=score,
        held_rmse_before_m=float(np.sqrt(held[:,5].mean())),held_rmse_after_m=float(np.sqrt(held[:,6].mean())),
        held_tilt_m_per_km=(tilt[:2]*1000).tolist(),applied=False,
        decision='Withhold. Candidate patches are not independently surveyed stable ground. No correction or field interval authorized.')
    key=summary['code'][:12]
    out=safe('reports/registration-'+key)
    if not out.exists():
        tmp=safe('reports/.partial-'+uuid.uuid4().hex)
        tmp.mkdir()
        for filename,header,values in [
            ('sections.csv','row,valid_cells,cut_m3,fill_m3',sections),
            ('patches.csv','split,x_m,y_m,slope,raw_median_m,trial_median_m,raw_mse_m2,trial_mse_m2',rows)]:
            with (tmp/filename).open('w',newline='') as f:
                w=csv.writer(f);w.writerow(header.split(','));w.writerows(values)
        summary['files']={p.name:sha(p) for p in tmp.iterdir()}
        save(tmp/'audit.json',summary)
        tmp.rename(out)
    else:
        prior=json.loads((out/'audit.json').read_text())
        if any(sha(out/name)!=h for name,h in prior['files'].items()):raise ValueError('audit digest')
    print(out.name,json.dumps(summary,indent=2))
if __name__=='__main__':main()
