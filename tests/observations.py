from pilot import *
import struct,zlib,unittest
def read_strips(file):
    # Independent little-endian classic TIFF decoder for our single-band deflate exports.
    buf=file.read_bytes()
    assert buf[:4]==b'II*\0'
    pos=struct.unpack_from('<I',buf,4)[0]
    tags={}
    for i in range(struct.unpack_from('<H',buf,pos)[0]):
        off=pos+2+i*12
        k,t,n,v=struct.unpack_from('<HHII',buf,off)
        if t not in (3,4,12):continue
        fmt='<'+str(n)+{3:'H',4:'I',12:'d'}[t]
        tags[k]=struct.unpack_from(fmt,buf,off+8 if struct.calcsize(fmt)<=4 else v)
    assert tags[259]==(8,) and tags[256]==tags[257]==(512,)
    assert tags[33550][:2]==(.5,.5) and tags[33922][3:5]==(585528.,5348307.) and 26910 in tags[34735]
    raw=b''.join(zlib.decompress(buf[o:o+n]) for o,n in zip(tags[273],tags[279]))
    return np.frombuffer(raw,dtype='<f4' if tags[258]==(32,) else 'u1').reshape(512,512)
class Survey(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.p=pilot()
        cls.x,cls.a=ingest('2014-11-01')
        cls.y,cls.b=ingest('2014-12-01')
    def test_01_reject(self):
        z,_=ingest('2014-11-10')
        with self.assertRaises(ValueError):check(self.x,z)
        for key in ('unit','vertical_datum','surface_kind'):
            with self.assertRaises(ValueError):check(self.x,{**self.y,key:None})
        _,j=ingest('2014-07-01')
        with self.assertRaises(ValueError):scale_guard(j,self.a)
    def test_02_control(self):
        with self.assertRaises(ValueError):check(self.x,self.y,[self.x['asset_id']],[self.x['asset_id']])
    def test_04_totals(self):
        d=self.b-self.a
        r=budget(d);rev=budget(-d)
        self.assertEqual(r['cut_m3'],rev['fill_m3'])
        self.assertEqual(r['gross_m3'],rev['gross_m3'])
        self.assertEqual(budget(self.a-self.a)['gross_m3'],0)
        self.assertEqual(r['net_m3'],d.sum(dtype=float)*.25)
        d[0]=np.nan
        self.assertEqual(budget(d)['excluded_area_m2'],128)
    def test_06_source(self):
        raw=[]
        for name in ['sr530_2014_11_01','sr530_2014_12_01']:
            with zipfile.ZipFile(safe('data/raw/'+name+'.zip')) as z,rio.MemoryFile(z.read(name+'.tif')) as m,m.open() as r:
                row,col=r.index(585528.125,5348306.875)
                n=512 if len(raw)==0 else 1024
                raw.append(r.read(1,window=((row,row+n),(col,col+n))).astype(float))
        a,b=raw
        ref=sum(b[i::2,j::2] for i in range(2) for j in range(2))*.25-a
        obs=read_strips(self.p/'difference.tif')
        self.assertTrue(np.allclose(obs,ref,rtol=0,atol=.00001))
        self.assertTrue(np.all(read_strips(self.p/'coverage.tif')==1))
        print('max cell delta m',np.abs(obs-ref).max())
    def test_export(self):
        saved=max(safe('runtime').glob('volume-*.csv'),key=lambda f:f.stat().st_mtime)
        self.assertEqual(saved.read_text(),(self.p/'volume_budget.csv').read_text())
if __name__=='__main__':unittest.main(verbosity=2)
