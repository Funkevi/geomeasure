"""Check failure paths without altering the active survey inputs."""
from pilot import *
from unittest.mock import patch
import app
from PySide6.QtCore import QProcess

run = safe("runs/b418b4fedbd50d12")
verify(run)
before = sha(run / "manifest.json")
original_safe = app.safe
withheld = safe(".local/temp/withheld-" + uuid.uuid4().hex + ".zip")

def withhold_december(name):
    if name == "data/raw/sr530_2014_12_01.zip":
        return withheld
    return original_safe(name)

# This redirects one lookup. The real archive and saved run remain on disk.
sys.argv.append("--test")
with patch.object(app, "safe", side_effect=withhold_december):
    with patch.object(QProcess, "start", side_effect=AssertionError("unexpected worker")):
        assert app.run_desktop() == 8
print("PASS missing December survey failed before starting a worker")
verify(run)
assert sha(run / "manifest.json") == before
print("PASS completed real run preserved")
