from pathlib import Path
import sys,zipfile,hashlib
root=Path.cwd()
if root!=Path(r'D:\Chatgpt projects\TerraMetrics-AI') or root.resolve()!=root:raise ValueError('location')
base=root/'dist/windows'
pkg=base/'TerraMetricsAI'
manifest=pkg/'files.sha256'
def digest(p):
    if p.resolve()!=p:raise ValueError('link')
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest().upper()
files=[f for f in pkg.rglob('*') if f.is_file() and f!=manifest]
def row(p,parent):return digest(p)+'  '+str(p.relative_to(parent))+'\n'
if sys.argv[1]=='manifest':
    manifest.write_text(''.join(row(p,pkg) for p in sorted(files)),encoding='utf8')
else:
    archive=base/'GeoMeasure-0.2.1-portable.zip'
    with zipfile.ZipFile(archive,'x',zipfile.ZIP_DEFLATED,compresslevel=1) as z:
        for p in files+[manifest]:z.write(p,p.relative_to(base))
    with zipfile.ZipFile(archive) as z:
        for p in files+[manifest]:
            with z.open(p.relative_to(base).as_posix()) as stream:
                if hashlib.file_digest(stream,'sha256').hexdigest().upper()!=digest(p):raise ValueError(p)
        print(len(z.namelist()),'ZIP entries verified')
    (base/'SHA256SUMS.txt').write_text(''.join(row(p,base) for p in [pkg/'TerraMetricsAI.exe',base/'TerraMetricsAI-Setup-x64.exe',archive]))
