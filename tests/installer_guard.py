"""Show that setup refuses to replace an existing GeoMeasure installation."""
from pilot import safe, sha, ROOT
import subprocess

installation = safe("installed")
exe = safe("dist/windows/TerraMetricsAI-Setup-x64.exe")
survey = safe("runs/b418b4fedbd50d12/manifest.json")
paths = [p for p in installation.rglob("*") if p.is_file()]
assert paths and (installation / "TerraMetricsAI.exe").is_file()
before = {p.relative_to(installation): (p.stat().st_size, p.stat().st_mtime_ns) for p in paths}
run_hash = sha(survey)
result = subprocess.run([str(exe), "--test"], cwd=ROOT, timeout=45, creationflags=subprocess.CREATE_NO_WINDOW)
assert result.returncode == 2, result.returncode
after = {p.relative_to(installation): (p.stat().st_size, p.stat().st_mtime_ns)
         for p in installation.rglob("*") if p.is_file()}
assert before == after
assert sha(survey) == run_hash
print(f"PASS setup refused replacement and preserved {len(before)} app files and the survey manifest")
