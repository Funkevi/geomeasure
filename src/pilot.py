import os,sys,hashlib,json,zipfile,csv,datetime as dt,shutil,uuid
from pathlib import Path
ROOT=Path(r'D:\Chatgpt projects\TerraMetrics-AI')
def safe(name):
    p=ROOT
    for part in str(name).replace('\\','/').split('/'):
        if not part or ':' in part or part.endswith((' ','.')) or Path(part).is_reserved(): raise ValueError('Invalid path')
        p=p/part
        if p.resolve()!=p or (p.exists() and p.lstat().st_file_attributes&1024): raise ValueError('Link')
    return p
if ROOT.resolve()!=ROOT or Path.cwd()!=ROOT or shutil.disk_usage(ROOT).free<500*1024**2: raise RuntimeError('Check D: root or capacity')
for k in 'TEMP TMP TMPDIR CPL_TMPDIR'.split(): os.environ[k]=str(safe('.local/temp'))
os.environ.update(PROJ_NETWORK='OFF',OPENBLAS_NUM_THREADS='1',GDAL_NUM_THREADS='1',GDAL_CACHEMAX='64')
import numpy as np,rasterio as rio
from rasterio.warp import reproject,Resampling
from rasterio.transform import from_origin
T=from_origin(585528,5348307,.5,.5)
N=512
D=-32767
def sha(p):
    with open(p,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def save(p,x):p.write_text(json.dumps(x,indent=2,allow_nan=False),encoding='utf8')
def ingest(day):
    stem='sr530_'+day.replace('-','_')
    p=safe('data/raw/'+stem+'.zip')
    meta=json.loads(safe('data/raw/item.json').read_text(encoding='utf8'))
    f,=[x for x in meta['files'] if x['name']==p.name]
    with p.open('rb') as h:
        if p.stat().st_size!=f['size'] or hashlib.file_digest(h,'md5').hexdigest()!=f['checksum']['value']:raise ValueError('checksum')
    with zipfile.ZipFile(p) as z:
        if sorted(z.namelist())!=sorted(stem+s for s in (['.tfw'] if day!='2014-12-01' else [])+['.tif','.tif.ovr','.tif.xml','.tif.aux.xml']) or sum(i.file_size for i in z.infolist())>190000000 or any((i.external_attr>>28)==10 for i in z.infolist()):raise ValueError('archive')
        xml=z.read(stem+'.tif.xml')
        datum='NAVD88 GEOID12A' if b'Elevation, in meters above NAVD88 (GEOID12A)' in xml else None
        with rio.MemoryFile(z.read(stem+'.tif')) as m,m.open() as a:
            if a.count!=1 or a.crs.to_epsg()!=(2285 if day=='2014-07-01' else 26910) or a.nodata!=D or a.scales!=(1.,) or a.offsets!=(0.,) or a.transform.e>=0:raise ValueError('grid')
            out=np.full((N,N),D,'float32')
            if a.crs.to_epsg()==26910:
                w=rio.windows.from_bounds(*rio.transform.array_bounds(N,N,T),a.transform)
                if day=='2014-12-01':
                    if a.window_transform(w)*rio.Affine.scale(2)!=T or w.width!=2*N or w.height!=2*N:raise ValueError('resolution')
                    block=a.read(1,window=w)
                    block[block==D]=np.nan
                    out=block.reshape(N,2,N,2).mean(axis=(1,3),dtype='float64').astype('float32')
                elif a.window_transform(w)!=T or w.width!=N or w.height!=N:raise ValueError('offset')
                else:out=a.read(1,window=w)
            else:reproject(rio.band(a,1),out,dst_transform=T,dst_crs='EPSG:26910',dst_nodata=D,resampling=Resampling.bilinear)
            info=dict(asset_id=stem,date=day,precision='day',path=p.relative_to(ROOT).as_posix(),sha256=sha(p),provider=f['url'],md5=f['checksum']['value'],revision=f['dateUploaded'],sensor='SfM',surface_kind='visible',vertical_datum=datum,unit='m' if datum else None,crs=str(a.crs),transform=list(a.transform),shape=a.shape,nodata=D,scale=1,offset=0,license='USGS release 10.5066/F7T72FPK',split='exploration',ingested=dt.datetime.now(dt.timezone.utc).isoformat())
            out[out==D]=np.nan
            return info,out
def check(x,y,controls=(),checks=()):
    if set(controls)&set(checks):raise ValueError('control leakage')
    for k in ['unit','vertical_datum','surface_kind']:
        if not x.get(k) or x[k]!=y.get(k):raise ValueError(k)
    if x['unit']!='m' or x['surface_kind']!='visible':raise ValueError('unsupported')
def budget(d):
    v=d[np.isfinite(d)].astype(float)
    if not v.size:raise ValueError('no overlap')
    cut=-v[v<0].sum()*.25
    fill=v[v>0].sum()*.25
    return dict(valid_cells=int(v.size),valid_area_m2=v.size*.25,excluded_area_m2=(d.size-v.size)*.25,cut_m3=cut,fill_m3=fill,net_m3=fill-cut,gross_m3=fill+cut)
def scale_guard(a,b):
    mask=np.isfinite(a)&np.isfinite(b)
    if not mask.any() or abs(np.median(a[mask]-b[mask]))>20:raise ValueError('Oso median shift exceeds review threshold, check units')
def pilot():
    (x,a),(y,b)=map(ingest,['2014-11-01','2014-12-01'])
    check(x,y)
    scale_guard(a,b)
    d=b-a
    stats=budget(d)
    key=hashlib.sha256((''.join(i['sha256'] for i in (x,y))+sha(Path(__file__))).encode()).hexdigest()[:16]
    target=safe('runs/'+key)
    if target.exists():
        verify(target)
        return target
    stage=safe('runs/.partial-'+uuid.uuid4().hex)
    stage.mkdir()
    save(stage/'sources.json',[x,y])
    save(stage/'alignment.json',dict(survey_pair_id=key,transform=list(T),crs='EPSG:26910',cell_m2=.25,vertical_scale=1,datum_shift_m=0,method='December 2x2 complete mean to November native grid',registration='unverified',control_set=None,checkpoint_set=None,flags=['water and vegetation unmasked','tilt unknown','November 10 excluded, missing vertical datum']))
    for name,grid in [('earlier',a),('later',b),('coverage',np.isfinite(d).astype('uint8')),('difference',d)]:
        nd=255 if name=='coverage' else D
        with rio.open(stage/(name+'.tif'),'w',driver='GTiff',crs='EPSG:26910',transform=T,count=1,width=N,height=N,dtype=grid.dtype,nodata=nd,compress='deflate') as r:
            r.write(np.where(np.isfinite(grid),grid,nd),1)
            r.update_tags(survey_pair_id=key,unit='binary' if nd==255 else 'm')
        with rio.open(stage/(name+'.tif')) as r:
            if r.transform!=T or r.crs.to_epsg()!=26910 or not np.array_equal(r.read(1,masked=True).filled(nd),np.where(np.isfinite(grid),grid,nd)):raise ValueError('reopen')
    with (stage/'volume_budget.csv').open('w',newline='') as h:
        w=csv.writer(h);w.writerow(['survey_pair_id','status','cell_m2',*stats]);w.writerow([key,'raw visible surfaces only',.25,*stats.values()])
    with (stage/'section.csv').open('w',newline='') as h:
        w=csv.writer(h);w.writerow(['survey_pair_id','x_m','y_m','earlier_m','later_m','change_m'])
        for i in range(N):w.writerow([key,*(T*(i+.5,256.5)),*[float(g[256,i]) if np.isfinite(g[256,i]) else '' for g in (a,b,d)]])
    save(stage/'summary.json',dict(id=key,**stats,dates=[x['date'],y['date']],interval95_m3=None,status='Unvalidated visible surface change'))
    save(stage/'manifest.json',dict(schema=1,stage='pilot',id=key,code=sha(Path(__file__)),inputs=[i['sha256'] for i in (x,y)],outputs={p.name:sha(p) for p in stage.iterdir()}))
    stage.rename(target)
    verify(target)
    return target
def verify(folder):
    m=json.loads((folder/'manifest.json').read_text())
    for n,h in m['outputs'].items():
        if sha(safe('runs/'+folder.name+'/'+n))!=h:raise ValueError('corrupt output')
if __name__=='__main__':
    p=pilot()
    print((p/'summary.json').read_text())

