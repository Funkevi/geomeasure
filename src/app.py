from pilot import *
import base64
from PySide6.QtGui import QImage
from PySide6.QtCore import QBuffer,QIODevice
def png(rgb):
    buf=QBuffer()
    buf.open(QIODevice.WriteOnly)
    im=QImage(rgb.data,N,N,N*3,QImage.Format_RGB888)
    if not im.save(buf,'PNG'):raise RuntimeError('PNG')
    return base64.b64encode(buf.data()).decode()
def render(p):
    verify(p)
    grids=[]
    for name in ['difference','earlier','later']:
        with rio.open(p/(name+'.tif')) as r:grids.append(r.read(1,masked=True).filled(np.nan))
    lo,hi=np.floor(np.nanmin(grids[1:])),np.ceil(np.nanmax(grids[1:]))
    maps=[]
    for i,g in enumerate(grids+[np.isfinite(grids[0]).astype(float)]):
        x=[g/2,2*(g-lo)/(hi-lo)-1,2*(g-lo)/(hi-lo)-1,g][i].clip(-1,1)
        rgb=np.stack([np.interp(x,[-1,0,1],c) for c in zip([186,72,0],[255,255,255],[20,88,200])],axis=-1)
        rgb[~np.isfinite(g) if i!=3 else g==0]=[7,26,51]
        maps.append(png(np.ascontiguousarray(rgb.astype('uint8'))))
    payload=dict(summary=json.loads((p/'summary.json').read_text()),maps=maps,lines=[np.where(np.isfinite(g),g,None).tolist() for g in grids[1:]],range=[int(lo),int(hi)],csv=(p/'volume_budget.csv').read_text())
    html=(Path(__file__).resolve().parent.parent/'web/index.html').read_text(encoding='utf8').replace('PAYLOAD',json.dumps(payload,allow_nan=False))
    dest=safe('runtime/'+p.name+'-'+hashlib.sha256(html.encode()).hexdigest()[:10]+'.html')
    if not dest.exists():
        tmp=safe('runtime/'+uuid.uuid4().hex+'.tmp')
        tmp.write_text(html,encoding='utf8')
        tmp.rename(dest)
    if dest.read_text(encoding='utf8')!=html:raise ValueError('HTML integrity')
    return dest
def launch(path):
    from PySide6.QtCore import QUrl,QTimer,QStandardPaths
    from PySide6.QtWidgets import QApplication,QMessageBox
    from PySide6.QtWebEngineCore import QWebEngineScript,QWebEngineProfile,QWebEnginePage,QWebEngineSettings
    from PySide6.QtWebEngineWidgets import QWebEngineView
    app=QApplication.instance() or QApplication(['GeoMeasure'])
    profile=QWebEngineProfile(app)
    profile.setHttpCacheType(QWebEngineProfile.MemoryHttpCache)
    profile.setPersistentCookiesPolicy(QWebEngineProfile.NoPersistentCookies)
    class Page(QWebEnginePage):
        def javaScriptConsoleMessage(self,level,message,line,source):
            request,_,body=message.partition(' ')
            if request in ('gm-read','gm-write','gm-area-read','gm-area-write'):
                from reviews import review
                from areas import area
                change,receive=(area,'receiveArea') if 'area' in request else (review,'receiveNotes')
                try:
                    edit=json.loads(body) if body else None
                    result=change(path.name.split('-')[0],edit)
                    result['saved']=bool(edit) and 'error' not in result
                except Exception:result={'error':'Could not save or load. Check storage, then close and reopen this window.'}
                self.runJavaScript(receive+'('+json.dumps(result)+')')
                return
            if message in ['stratatally-theme-'+m for m in ('Light','Dark','System')]:
                tmp=safe('runtime/'+uuid.uuid4().hex+'.tmp')
                tmp.write_text(message.split('-')[-1])
                tmp.replace(pref)
            elif '--test' in sys.argv:print(line,message[:120],flush=True)
        def acceptNavigationRequest(self,url,t,main):
            return url==QUrl.fromLocalFile(str(path))
    pref=safe('runtime/theme.txt')
    initial=pref.read_text().strip() if pref.exists() else 'System'
    page=Page(profile,app)
    from scheme import follow_device_theme
    follow_device_theme(app,page)
    script=QWebEngineScript()
    script.setInjectionPoint(QWebEngineScript.DocumentCreation)
    script.setWorldId(QWebEngineScript.MainWorld)
    script.setSourceCode('window.desktopMode='+json.dumps(initial))
    if '--browser' not in sys.argv:page.scripts().insert(script)
    page.settings().setAttribute(QWebEngineSettings.LocalContentCanAccessRemoteUrls,False)
    page.settings().setAttribute(QWebEngineSettings.LocalContentCanAccessFileUrls,False)
    view=QWebEngineView()
    view.setPage(page)
    view.setWindowTitle('GeoMeasure · Survey review')
    view.resize(1180,930)
    def download(d):
        if d.url().scheme()!='data' or not d.url().toString().startswith('data:text/csv'):return
        kind=d.suggestedFileName().split('-')[0]
        name=(kind if kind in ('section','area') else 'volume')+'-'+uuid.uuid4().hex[:10]+'.csv'
        dest=safe('runtime/'+name)
        d.setDownloadDirectory(str(dest.parent))
        d.setDownloadFileName(name)
        d.accept()
        if '--test' not in sys.argv:
            d.isFinishedChanged.connect(lambda:QMessageBox.information(view,'GeoMeasure',str(dest) if dest.exists() else 'Save failed'))
    profile.downloadRequested.connect(download)
    if '--test' in sys.argv:
        out=safe('docs/images')
        out.mkdir(exist_ok=True)
        steps=iter([('overview',"theme.value='Light';theme.onchange()"),('input','inputs.showModal()'),('analysis','inputs.close();slider.value=210;section();layers.children[1].click()'),('area','layers.children[0].click();startArea();moveCorner(150,170);areaPanel.scrollIntoView({block:"end"})'),('results',"cancelArea();scrollTo(0,0);theme.value='Dark';theme.onchange();layers.children[0].click()"),('export','prepareSection();report.showModal()'),('notes','report.close();profileFile.click();showNotes()'),('mobile','notesDialog.close();csv.click()'),('zoom','')])
        def advance():
            step=next(steps,None)
            if not step:
                ok='--browser' in sys.argv or pref.read_text()=='Dark'
                pref.write_text(initial)
                app.exit(0 if ok else 7);return
            name,js=step
            if name=='mobile':view.resize(360,900)
            if name=='zoom':view.resize(1180,930);view.setZoomFactor(2)
            if name=='results':js+=";if(root.dataset.theme!=='Dark'||slider.value!=='210')throw Error('theme')"
            def capture():
                if not view.grab().save(str(safe('docs/images/'+name+'.png'))):app.exit(4);return
                advance()
            page.runJavaScript(js+';window.ready===true && map.naturalWidth===512 && values.children.length===4 && root.scrollWidth<=innerWidth',lambda ok:QTimer.singleShot(600,capture) if ok else app.exit(3))
        page.loadFinished.connect(lambda ok:QTimer.singleShot(700,advance) if ok else app.exit(2))
        QTimer.singleShot(35000,lambda:app.exit(5))
    view.load(QUrl.fromLocalFile(str(path)))
    view.show()
    code=app.exec()
    import shiboken6
    shiboken6.delete(view)
    shiboken6.delete(page)
    shiboken6.delete(profile)
    return code
def run_desktop():
    from PySide6.QtWidgets import QApplication,QProgressDialog,QMessageBox,QComboBox,QPushButton,QHBoxLayout,QWidget,QLabel,QProgressBar,QDialog,QVBoxLayout
    from PySide6.QtCore import QProcess,QEventLoop,QLockFile,Qt
    app=QApplication(['GeoMeasure'])
    app.setQuitOnLastWindowClosed(False)
    app.setStyleSheet('QProgressDialog,QMessageBox{background:#F2F7FF;color:#09254A} QLabel{color:#09254A} QPushButton{background:#BA4800;color:white;padding:10px;border:2px solid #BA4800;border-radius:6px} QPushButton:focus{border-color:#1458C8} QProgressBar{background:white;border:1px solid #39577B} QProgressBar::chunk{background:#1458C8}')
    lock=QLockFile(str(safe('runtime/desktop.lock')))
    test='--test' in sys.argv
    def error(msg):
        if test:print(msg,flush=True)
        else:QMessageBox.warning(None,'GeoMeasure',msg)
        return 8
    if not lock.tryLock(0):return error('A review session is already running. Close it before reopening.')
    for day in ['11','12']:
        if not safe('data/raw/sr530_2014_'+day+'_01.zip').is_file():
            return error('Missing Oso survey. Restore the November 1 and December 1 USGS ZIP files in data/raw using scripts/fetch.ps1. Saved runs remain available.')
    proc=QProcess()
    wait=QEventLoop()
    progress=QDialog()
    progress.setWindowTitle('GeoMeasure')
    layout=QVBoxLayout(progress)
    layout.setContentsMargins(24,20,24,20)
    layout.addWidget(QLabel('Oso, Washington  |  November to December 2014'))
    layout.addWidget(QLabel('Checking surveys and calculating surface change…'))
    bar=QProgressBar()
    bar.setRange(0,0)
    layout.addWidget(bar)
    controls=QHBoxLayout()
    layout.addLayout(controls)
    controls.addWidget(QLabel('Theme'))
    selector=QComboBox()
    selector.setAccessibleName('Theme')
    selector.addItems(['System','Light','Dark'])
    pref=safe('runtime/theme.txt')
    if pref.exists():selector.setCurrentText(pref.read_text().strip())
    controls.addWidget(selector)
    controls.addStretch()
    cancel=QPushButton('Cancel')
    controls.addWidget(cancel)
    def colors(*args):
        mode=selector.currentText()
        dark=mode=='Dark' or (mode=='System' and app.styleHints().colorScheme()==Qt.ColorScheme.Dark)
        bg,fg,button,ink,focus=('#071A33','#FFFFFF','#FF973D','#071A33','#90C5FF') if dark else ('#FFFFFF','#09254A','#BA4800','#FFFFFF','#1458C8')
        app.setStyleSheet(f'QDialog,QMessageBox,QLabel,QComboBox,QAbstractItemView{{background:{bg};color:{fg};font-size:14px}} QPushButton,QComboBox{{padding:9px;border-radius:6px;border:2px solid {button}}} QPushButton{{color:{ink};background:{button}}} QPushButton:focus,QComboBox:focus{{border-color:{focus}}} QProgressBar{{background:{bg};border:1px solid {fg}}} QProgressBar::chunk{{background:{button}}}')
    def choose(mode):
        colors()
        temp=safe('runtime/'+uuid.uuid4().hex+'.tmp')
        temp.write_text(mode)
        temp.replace(pref)
    selector.currentTextChanged.connect(choose)
    app.styleHints().colorSchemeChanged.connect(colors)
    colors()
    cancelled=False
    def abort():
        nonlocal cancelled
        cancelled=True
        proc.kill()
    cancel.clicked.connect(progress.reject)
    progress.rejected.connect(abort)
    proc.finished.connect(wait.quit)
    proc.errorOccurred.connect(wait.quit)
    proc.start(sys.executable,['-B',str(Path(__file__).resolve()),'--web'])
    progress.show()
    if test:
        original=selector.currentText()
        selector.setCurrentText('Dark')
        selector.setCurrentText('Light')
        selector.setCurrentText(original)
        if '--cancel' in sys.argv:
            from PySide6.QtCore import QTimer
            QTimer.singleShot(100,cancel.click)
    wait.exec()
    progress.hide()
    app.styleHints().colorSchemeChanged.disconnect(colors)
    if cancelled:
        proc.waitForFinished(5000)
        if test:print('Cancelled owned calculation',flush=True)
        return 0
    if '--cancel' in sys.argv:return 9
    if proc.exitCode()!=0 or proc.error()!=QProcess.UnknownError:
        return error('Calculation blocked. Verify both original USGS archives and free space on D:. The previous run remains saved. Run the CLI for diagnostics.')
    name=bytes(proc.readAllStandardOutput()).decode().strip()
    path=safe('runtime/'+Path(name).name)
    if not path.is_file() or path.suffix!='.html':return error('Missing local view. Reopen to retry.')
    app.setQuitOnLastWindowClosed(True)
    return launch(path)
if __name__=='__main__':
    os.environ['QTWEBENGINE_CHROMIUM_FLAGS']='--disable-gpu --disable-background-networking --disable-disk-cache'
    if '--web' in sys.argv:
        print(render(pilot()),flush=True)
    else:sys.exit(run_desktop())

