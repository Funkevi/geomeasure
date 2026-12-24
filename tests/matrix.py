"""Interface matrix for GeoMeasure using the saved Oso run in an isolated browser profile."""
import json, os, shutil, subprocess, sys, uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def run_matrix(url, ready, steps, **extra):
    profile = ROOT / '.local/temp' / ('m' + uuid.uuid4().hex[:8])
    profile.mkdir(parents=True)
    config = profile / 'config.json'
    env = os.environ.copy()
    # Chrome refuses remote debugging unless the user folder contains AppData/Local.
    folders = dict(USERPROFILE='u', LOCALAPPDATA='u/AppData/Local', APPDATA='u/AppData/Roaming', TEMP='t', TMP='t')
    for key, name in folders.items():
        (profile / name).mkdir(parents=True, exist_ok=True)
        env[key] = str(profile / name)
    config.write_text(json.dumps(dict(url=url, ready=ready, steps=steps, profile=str(profile / 'c'), **extra)), encoding='utf8')
    try:
        return subprocess.run([r'D:\nodejs\node.exe', str(Path(__file__).with_name('matrix.mjs')), str(config)], cwd=ROOT, env=env, timeout=150).returncode
    finally:
        shutil.rmtree(profile, ignore_errors=True)

from app import render
from pilot import safe

steps = [
    dict(do="slider.focus();slider.value=210;section()", keys=['ArrowRight'], expect="sectionText.textContent.includes('211')", label='arrow keys move the section'),
    dict(do="document.querySelector('header button').focus()", keys=['Enter'], expect="document.getElementById('help').open", label='Enter opens Help'),
    dict(keys=['Escape'], expect="!document.getElementById('help').open", label='Escape closes Help'),
    dict(do="showNotes();author.value='Interface check';note.value='W'.repeat(600);document.querySelector('#notesDialog .primary').click()", expect="entries.length===1&&document.documentElement.scrollWidth<=innerWidth&&notesDialog.scrollWidth<=notesDialog.clientWidth", label='600 character note saved without overflow'),
    dict(reload=True, do="showNotes()", expect="entries.length===1", label='note survives reopening'),
    dict(do="author.value='Interface check';revert.click()", expect="entries.length===2&&entries[0].action==='undo'", label='undo keeps both revisions'),
    dict(do="notesDialog.close();areaEdit.focus()", keys=['Enter', 'ArrowLeft', 'ArrowUp'], expect="draft&&draft[0].join()==='191,191'&&document.activeElement===corners.children[0]", label='area marked and moved from the keyboard'),
    dict(do="reviewArea.click();areaAuthor.value='Interface check';areaReason.value='W'.repeat(600);saveArea.click()", expect="areaRows.length===1&&!draft&&areaDialog.scrollWidth<=areaDialog.clientWidth&&document.documentElement.scrollWidth<=innerWidth", label='area saved with a 600 character reason without overflow'),
    dict(reload=True, expect="savedArea.length===4&&outline.children[0].getAttribute('points').startsWith('191,191')", label='area drawn again after reopening'),
    dict(do="const other=JSON.parse(localStorage.getItem(areaKey));other.unshift({...other[0],rev:2});localStorage.setItem(areaKey,JSON.stringify(other));startArea();moveCorner(100,100);reviewArea.click();areaRows=areaRows.slice(1);areaAuthor.value='Interface check';areaReason.value='Second';saveArea.click()", expect="areaStatus.textContent.includes('Newer revision')&&draft[0].join()==='100,100'", label='stale area save refused and the draft kept'),
    dict(do="saveArea.click()", expect="areaRows.length===3&&savedArea[0].join()==='100,100'", label='area saved after reading the newer version'),
    dict(do="undoArea.click()", expect="areaRows.length===4&&savedArea[0].join()==='191,191'", label='area undo returns to the version before'),
    dict(do="areaDialog.close();startArea()", drag=['corners.children[0]', -44, -22], expect="Math.abs(draft[0][0]-140)<=1&&Math.abs(draft[0][1]-165)<=1", label='mouse drags a corner all the way', show="draft[0].join()"),
    dict(do="corner=1", drag=['map', 0, 0], expect="Math.abs(draft[1][0]-256)<=1&&slider.value==='256'", label='clicking the map moves the chosen corner, not the section', show="draft[1].join()+' row '+slider.value"),
    dict(do="cancelArea();prepareSection()", expect="savedArea[0].join()==='191,191'&&decodeURIComponent(areaFile.href).includes('POLYGON')", label='cancel restores the saved area and its file'),
    dict(do="areaDialog.close();notesDialog.close();slider.value=210;section();theme.value='Dark';theme.onchange()", expect="slider.value==='210'&&root.dataset.theme==='Dark'", label='theme change keeps the section'),
]
sys.exit(run_matrix(render(safe('runs/b418b4fedbd50d12')).as_uri(), 'window.ready===true', steps))
