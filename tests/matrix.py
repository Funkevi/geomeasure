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
    dict(do="notesDialog.close();slider.value=210;section();theme.value='Dark';theme.onchange()", expect="slider.value==='210'&&root.dataset.theme==='Dark'", label='theme change keeps the section'),
]
sys.exit(run_matrix(render(safe('runs/b418b4fedbd50d12')).as_uri(), 'window.ready===true', steps))
