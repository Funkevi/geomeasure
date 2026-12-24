from pilot import *
from PySide6.QtWidgets import QApplication
from PySide6.QtCore import QTimer,QUrl
from PySide6.QtWebEngineCore import QWebEnginePage,QWebEngineProfile,QWebEngineSettings
import shiboken6
os.environ.update(QT_QPA_PLATFORM='offscreen',QTWEBENGINE_CHROMIUM_FLAGS='--disable-gpu --disable-background-networking --disable-disk-cache')
app=QApplication(['GeoMeasure'])
profile=QWebEngineProfile(app)
page=QWebEnginePage(profile,app)
from app import render
url=QUrl.fromLocalFile(str(render(safe('runs/b418b4fedbd50d12'))))
checks=iter([
"theme.value='Dark';theme.onchange();root.dataset.theme==='Dark' && localStorage.getItem(pref)==='Dark'",
"theme.value==='Dark' && root.dataset.theme==='Dark' && map.naturalWidth===512",
"theme.value='Light';theme.onchange();root.dataset.theme==='Light' && notice.textContent.includes('session')",
"theme.value='System';theme.onchange();root.dataset.theme===(os.matches?'Dark':'Light')"])
def step(ok):
    if not ok:app.exit(1);return
    js=next(checks,None)
    if not js:app.exit(0);return
    def done(result):
        print('PASS' if result else 'FAIL',js,flush=True)
        if not result:app.exit(2);return
        if 'localStorage.getItem' in js:page.triggerAction(QWebEnginePage.Reload)
        elif 'naturalWidth' in js:
            page.settings().setAttribute(QWebEngineSettings.LocalStorageEnabled,False)
            page.triggerAction(QWebEnginePage.Reload)
        else:QTimer.singleShot(20,lambda:step(True))
    page.runJavaScript(js,done)
page.loadFinished.connect(lambda ok:QTimer.singleShot(250,lambda:step(ok)))
QTimer.singleShot(45000,lambda:app.exit(3))
page.load(url)
rc=app.exec()
shiboken6.delete(page)
shiboken6.delete(profile)
sys.exit(rc)
