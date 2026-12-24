"""Run the actual local view with a disposable review store and real section data."""
from pilot import *
from PySide6.QtCore import QTimer,Qt
from PySide6.QtWidgets import QApplication
from PySide6.QtWebEngineWidgets import QWebEngineView
from PySide6.QtTest import QTest
import app,reviews,time
os.environ.update(QT_QPA_PLATFORM='offscreen',QTWEBENGINE_CHROMIUM_FLAGS='--disable-gpu --disable-background-networking --disable-disk-cache')
browser='--browser' in sys.argv
# Use the same database implementation in an isolated test database.
database='.local/temp/'+uuid.uuid4().hex+'.sqlite'
reviews.review.__defaults__=(None,database)
gui=QApplication(['GeoMeasure'])
path=app.render(safe('runs/b418b4fedbd50d12'))
print(path.name,'browser' if browser else 'desktop',flush=True)
actions=iter([
('Ready','window.ready && map.naturalWidth===512'),
('Choose a real section','slider.value=210;section();slider.focus();document.activeElement===slider'),
('Move by keyboard','slider.value==="211" && sectionText.textContent.includes("211")'),
('Review dialog','showNotes();notesDialog.open'),
('Save selected observation',"""author.value="GeoMeasure numerical check";note.value=sectionText.textContent;document.querySelector('#notesDialog .primary').click();true"""),
('Review stored','entries.length===1 && entries[0].section===211 && entries[0].note===sectionText.textContent'),
('Dismiss with Escape','!notesDialog.open'),
('Reload from storage','showNotes();notesDialog.open'),
('History survived reload','entries.length===1 && entries[0].section===211 && historyList.textContent.includes("211")'),
('Anonymous undo rejected','revert.click();noteStatus.textContent.includes("reviewer") && entries.length===1'),
('Undo click','author.value="GeoMeasure numerical check";revert.click();true'),
('Reversal preserved both revisions','entries.length===2 && entries[0].action==="undo" && revert.disabled'),
('Section CSV',"""notesDialog.close();prepareSection();decodeURIComponent(profileFile.href).split('\\n').length===514 && decodeURIComponent(csv.href).includes(s.id)"""),
('Focus Help before reverse tab',"document.querySelector('header button').focus();true"),
('Theme control keyboard focus','document.activeElement===theme && getComputedStyle(theme).outlineStyle==="solid" && parseFloat(getComputedStyle(theme).outlineWidth)>=2')])
def tick():
    views=[v for v in gui.topLevelWidgets() if isinstance(v,QWebEngineView)]
    if not views:gui.exit(11);return
    v=views[0]
    item=next(actions,None)
    if item is None:gui.exit(0);return
    label,js=item
    def check(ok):
        if label=="Ready" and not ok and time.monotonic()<startup_deadline:
            QTimer.singleShot(250,lambda:v.page().runJavaScript(js,check))
            return
        print('PASS' if ok else 'FAIL',label,flush=True)
        if not ok:gui.exit(12);return
        if label=='Choose a real section':QTest.keyClick(v.focusProxy(),Qt.Key_Right)
        if label=='Focus Help before reverse tab':QTest.keyClick(v.focusProxy(),Qt.Key_Backtab)
        if label=='Review stored':QTest.keyClick(v.focusProxy(),Qt.Key_Escape)
        if label=='Dismiss with Escape':v.reload()
        QTimer.singleShot(2000 if label=='Dismiss with Escape' else 400,tick)
    v.page().runJavaScript(js,check)
startup_deadline=time.monotonic()+18
QTimer.singleShot(2600,tick)
QTimer.singleShot(45000,lambda:gui.exit(13))
sys.exit(app.launch(path))



