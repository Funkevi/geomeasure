"""Extract a validated GeoMeasure package into an empty project-only path and launch without Python on PATH."""
from pilot import *
import subprocess,ctypes
from PySide6.QtCore import QLockFile
def smoke():
    base=safe('dist/windows')
    archive=base/'GeoMeasure-0.2.1-portable.zip'
    if sha(archive).upper()+'  '+archive.name not in (base/'SHA256SUMS.txt').read_text():raise ValueError('unreviewed archive')
    if shutil.disk_usage(ROOT).free<3*1024**3:raise RuntimeError('disk')
    mem=(ctypes.c_ulonglong*8)();mem[0]=64
    ctypes.windll.kernel32.GlobalMemoryStatusEx(mem)
    if mem[2]<1600*1024**2:raise RuntimeError('low memory')
    dest=safe('.local/state/GeoMeasure test \u0394 021')
    if dest.exists():raise FileExistsError('Retain prior extracted edition. Use a fresh target for a new release.')
    with zipfile.ZipFile(archive) as z:
        entries=z.infolist()
        if len(entries)!=4913 or len({e.filename.casefold() for e in entries})!=len(entries):raise ValueError('entry count')
        if sum(e.file_size for e in entries)>700000000:raise ValueError('expansion')
        for e in entries:
            path=Path(e.filename)
            if path.is_absolute() or not e.filename.startswith('TerraMetricsAI/') or e.external_attr>>28==10 or any(s in ('..','.') or s.endswith(('.',' ')) or ':' in s or Path(s).is_reserved() for s in path.parts):raise ValueError('archive path')
        dest.mkdir()
        for e in entries:
            out=dest/e.filename
            out.parent.mkdir(parents=True,exist_ok=True)
            if out.parent.resolve()!=out.parent:raise ValueError('link')
            with z.open(e) as src,out.open('xb') as dst:shutil.copyfileobj(src,dst)
    print('Extracted 4913 files with CRC checks',flush=True)
    exe=dest/'TerraMetricsAI/TerraMetricsAI.exe'
    if sha(exe)!=sha(safe('installed/TerraMetricsAI.exe')):raise ValueError('executable mismatch')
    env=os.environ.copy()
    env['PATH']=r'C:\Windows\System32;C:\Windows'
    env['QT_QPA_PLATFORM']='offscreen'
    def start():
        return subprocess.run([str(exe),'--test'],cwd=ROOT,env=env,creationflags=subprocess.CREATE_NO_WINDOW,timeout=180).returncode
    lock=QLockFile(str(safe('runtime/desktop.lock')))
    if not lock.tryLock(0):raise RuntimeError('existing desktop')
    try:
        if start()!=2:raise ValueError('busy desktop did not block launch')
    finally:lock.unlock()
    print('Active desktop lock blocked second launch',flush=True)
    if start()!=0:raise ValueError('extracted launch')
    print('Extracted app exit 0, Unicode and spaces, system-only PATH, shared real survey inputs')
if __name__=='__main__':smoke()
