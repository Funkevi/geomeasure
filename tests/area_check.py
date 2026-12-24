"""Review areas on the saved Oso run: storage, measurement against GDAL, desktop editing and export."""
from pilot import *
import csv, io, random, sqlite3
from areas import area, check_outline
from rasterio.features import rasterize
from PySide6.QtCore import QEventLoop, QTimer, Qt
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication
from PySide6.QtWebEngineWidgets import QWebEngineView
import app, areas

os.environ.update(QT_QPA_PLATFORM='offscreen', QTWEBENGINE_CHROMIUM_FLAGS='--disable-gpu --disable-background-networking --disable-disk-cache')
PAIR = 'b418b4fedbd50d12'
run = safe('runs/' + PAIR)
before = {p.name: sha(p) for p in run.iterdir()}
with rio.open(run / 'difference.tif') as r:
    change = r.read(1, masked=True).filled(np.nan)

# Storage
file = '.local/temp/' + uuid.uuid4().hex + '.sqlite'
square = [[10, 10], [110, 10], [110, 60], [10, 60]]
wider = [[10, 10], [140, 10], [110, 60], [10, 60]]
edit = dict(rev=0, points=square, author='GeoMeasure numerical test', reason='First outline', action='save')
call = lambda **k: area(PAIR, {**edit, **k}, file)
assert area(PAIR, None, file) == dict(rows=[])
assert call()['rows'][0]['points'] == square
assert 'error' in call() and len(area(PAIR, None, file)['rows']) == 1
assert call(rev=1, points=wider)['rows'][0]['points'] == wider
one = call(rev=2, action='undo')['rows'][0]
two = call(rev=3, action='undo')['rows'][0]
assert (one['points'], one['reason'], two['points'], two['reason']) == (square, 'Undo revision 2', [], 'Undo revision 1')
bad = dict(two_corners=square[:2], crossing=[[0, 0], [9, 9], [9, 0], [0, 9]], folded=[[0, 0], [9, 0], [4, 0]], repeated=[[0, 0], [0, 0], [9, 9]],
           touching=[[0, 0], [9, 0], [9, 9], [4, 0], [0, 9]], outside=[[0, 0], [513, 0], [9, 9]], fraction=[[0, 0], [9.5, 0], [9, 9]], flag=[[0, 0], [True, 0], [9, 9]], many=[[i, i * i % 500] for i in range(41)])
for change_ in [dict(action='undo'), dict(author=' '), dict(reason=''), dict(action='erase'), dict(extra=1)] + [dict(points=p) for p in bad.values()]:
    try: call(rev=4, **change_)
    except ValueError: pass
    else: raise AssertionError(change_)
assert len(area(PAIR, None, file)['rows']) == 4
with sqlite3.connect(safe(file)) as con: assert con.execute('pragma integrity_check').fetchone()[0] == 'ok'
con.close()
print('PASS outlines saved, stale save refused, two undos kept every version, 14 invalid edits refused')

# Desktop
areas.area.__defaults__ = (None, '.local/temp/' + uuid.uuid4().hex + '.sqlite')
gui = QApplication(['GeoMeasure'])
path = app.render(run)

def reference(p):
    """The same budget from GDAL's own polygon mask."""
    ring = [T * tuple(x) for x in p + p[:1]]
    mask = rasterize([dict(type='Polygon', coordinates=[ring])], out_shape=(N, N), transform=T).astype(bool)
    v = change[mask].astype(float)
    return [int(np.isfinite(v).sum()), -v[v < 0].sum() * .25, v[v > 0].sum() * .25]

def on_edge(p):
    """Cells whose centre lies exactly on an outline edge. Counting them inside or outside is equally right."""
    row, col = np.mgrid[1:2 * N:2, 1:2 * N:2]
    hit = np.zeros((N, N), bool)
    for (ax, ay), (bx, by) in zip(p, p[1:] + p[:1]):
        ax, ay, bx, by = 2 * ax, 2 * ay, 2 * bx, 2 * by
        hit |= ((bx - ax) * (row - ay) == (by - ay) * (col - ax)) & (col >= min(ax, bx)) & (col <= max(ax, bx)) & (row >= min(ay, by)) & (row <= max(ay, by))
    return hit

def agrees(p, got):
    """Exactly equal to GDAL, except for the cells centred on an edge."""
    want, ties = reference(p), on_edge(p)
    slack = abs(change[ties]).sum() * .25 + 1e-6
    assert abs(got[0] - want[0]) <= ties.sum() and all(abs(a - b) <= slack for a, b in zip(got[1:], want[1:])), (p, got, want)
    return not ties.any()

def pause(ms):
    loop = QEventLoop(); QTimer.singleShot(ms, loop.quit); loop.exec()

def steps():
    view, = [v for v in gui.topLevelWidgets() if isinstance(v, QWebEngineView)]
    def js(code):
        out, loop = [], QEventLoop()
        view.page().runJavaScript(code, lambda v: (out.append(v), loop.quit()))
        QTimer.singleShot(15000, loop.quit)
        loop.exec()
        return out[0]
    def expect(code, label):
        for _ in range(60):
            if js(code): print('PASS', label, flush=True); return
            pause(100)
        raise AssertionError(label)
    def key(*keys, mod=Qt.NoModifier):
        for k in keys: QTest.keyClick(view.focusProxy(), k, mod); pause(60)
    expect('window.ready===true&&map.naturalWidth===512', 'page ready')

    draw = random.Random(530)
    shapes = [square, wider, [[0, 0], [512, 0], [512, 512], [0, 512]], [[0, 0], [512, 256], [0, 512], [200, 256]]] + [p for k, p in bad.items() if k in ('crossing', 'folded', 'repeated', 'touching')]
    shapes += [[[draw.randint(0, 512), draw.randint(0, 512)] for _ in range(draw.randint(3, 8))] for _ in range(400)]
    page = json.loads(js('JSON.stringify(%s.map(p=>[crossesItself(p),(m=>[m.valid,m.cut,m.fill])(measure(p))]))' % json.dumps(shapes)))
    simple = exact = 0
    for p, (crossed, got) in zip(shapes, page):
        try: check_outline(p); valid = True
        except ValueError: valid = False
        assert valid != crossed, p
        if not valid: continue
        simple += 1; exact += agrees(p, got)
    print(f'     {len(shapes)} outlines, {simple} valid. {exact} without cells centred on an edge match GDAL exactly, the rest differ only by such cells')
    assert simple > 60 and exact > 30
    full = json.loads((run / 'summary.json').read_text())
    whole = page[2][1]
    assert whole[0] == full['valid_cells'] and abs(whole[1] - full['cut_m3']) < 1e-6 and abs(whole[2] - full['fill_m3']) < 1e-6
    print('PASS page and storage agree on every outline, and the full window equals the saved budget')

    js('areaEdit.click()')
    expect('corners.children.length===4&&document.activeElement===corners.children[0]', 'editing starts on the first corner')
    key(Qt.Key_Left, Qt.Key_Up); key(Qt.Key_Right, mod=Qt.ShiftModifier)
    expect('draft[0].join()==="201,191"', 'arrow keys move a corner by one cell, Shift by ten')
    js('addCorner.click()')
    expect('draft.length===5&&corner===1&&document.activeElement===corners.children[1]', 'corner added and selected')
    key(Qt.Key_Delete)
    expect('draft.length===4', 'Delete removes the corner')
    js('corner=0;moveCorner(400,250)')
    expect('reviewArea.disabled&&areaText.textContent.includes("crosses itself")', 'crossing outline cannot be saved')
    js("moveCorner(150,170);theme.value='Dark';theme.onchange();slider.value=300;section();layers.children[1].click()")
    expect('draft[0].join()==="150,170"&&corners.children.length===4', 'theme, section and layer changes keep the draft')
    js("layers.children[0].click();reviewArea.click()")
    expect('areaStatus.textContent.includes("Latest")', 'history read before saving')
    js("areaAuthor.value='=Interface test';saveArea.click()")
    expect('areaStatus.textContent.includes("reason")&&!areaRows.length', 'missing reason refused')
    js("areaReason.value='Test, with \"quotes\"';saveArea.click()")
    expect('areaRows.length===1&&!draft&&saveArea.disabled&&areaHistory.textContent.includes("4 corners")', 'area saved')
    view.reload(); pause(1500)
    expect('window.ready===true&&savedArea.length===4&&outline.children[0].getAttribute("points").startsWith("150,170")', 'area drawn again after reopening')
    saved = js('JSON.stringify(savedArea)')
    js("document.querySelector('aside .primary').click()")
    expect('!areaFile.hidden&&areaFile.download==="area-1.csv"', 'area file offered in the report')
    row, = csv.DictReader(io.StringIO(js('decodeURIComponent(areaFile.href.split("utf-8,")[1])')))
    ring = ', '.join('%.10g %.10g' % (T * tuple(p)) for p in json.loads(saved) + json.loads(saved)[:1])
    agrees(json.loads(saved), [int(row['valid_cells']), float(row['cut_m3']), float(row['fill_m3'])])
    assert abs(float(row['fill_m3']) - float(row['cut_m3']) - float(row['net_m3'])) < 1e-9
    assert row['outline_epsg26910'] == 'POLYGON ((' + ring + '))' and row['reviewer'] == "'=Interface test" and row['reason'] == 'Test, with "quotes"'
    print('PASS area file has the same numbers, map coordinates and quoted text')
    area(PAIR, dict(edit, rev=1, points=square, reason='Saved in another window'))
    js("report.close();startArea();moveCorner(140,160);reviewArea.click()"); pause(400)
    js("areaRows=areaRows.slice(1);areaAuthor.value='Interface test';areaReason.value='Stale';saveArea.click()")
    expect('areaStatus.textContent.includes("Newer revision")&&draft[0].join()==="140,160"&&areaRows.length===2', 'stale save refused and the draft kept')
    js('saveArea.click()')
    expect('areaRows.length===3&&savedArea[0].join()==="140,160"', 'saved after reading the newer version')
    js('undoArea.click()')
    expect('areaRows.length===4&&savedArea[0].join()==="10,10"', 'undo returns to the version before')
    assert before == {p.name: sha(p) for p in run.iterdir()}
    print('PASS survey run unchanged')

def main():
    try: steps(); gui.exit(0)
    except Exception as error: print('FAIL', repr(error), flush=True); gui.exit(12)
preference = safe('runtime/theme.txt'); saved_theme = preference.read_bytes() if preference.exists() else None
QTimer.singleShot(2000, main)
QTimer.singleShot(90000, lambda: gui.exit(13))
code = app.launch(path)
if saved_theme is not None: preference.write_bytes(saved_theme)
sys.exit(code)
