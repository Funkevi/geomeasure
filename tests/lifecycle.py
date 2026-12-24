"""Rehearse local removal, rollback and reinstall with reversible directory moves."""
from pathlib import Path
import ctypes
import os
import shutil
import sqlite3
import subprocess
import uuid

from pilot import ROOT, safe, sha, verify
from PySide6.QtCore import QLockFile

PAIR = "b418b4fedbd50d12"
EXE = "TerraMetricsAI.exe"
PREVIOUS = "18b114bef2c88e64a9656ac03812675f16ddd8c80314e9fb9c27408b29814fd4"  # published 0.2.0 launcher
SUMS = {name.replace("\\", "/").split("/")[-1]: digest.lower() for digest, name in
        (row.split(maxsplit=1) for row in safe("dist/windows/SHA256SUMS.txt").read_text().splitlines())}
CURRENT, SETUP = SUMS[EXE], SUMS["TerraMetricsAI-Setup-x64.exe"]

def check_digest(path, expected):
    if sha(path) != expected:
        raise ValueError(f"Unexpected digest for {path.name}")

def run_binary(path, expected=0):
    env = os.environ.copy()
    env["PATH"] = r"C:\Windows\System32;C:\Windows"
    rc = subprocess.run([str(path), "--test"], cwd=ROOT, env=env,
                        timeout=240, creationflags=subprocess.CREATE_NO_WINDOW).returncode
    if rc != expected:
        raise RuntimeError(f"{path.name} exited {rc}, expected {expected}")

def review_contents(path):
    with sqlite3.connect(path.as_uri() + "?mode=ro", uri=True) as connection:
        assert connection.execute("PRAGMA integrity_check").fetchone() == ("ok",)
        return tuple(connection.iterdump())

def main():
    if shutil.disk_usage(ROOT).free < 3 * 1024**3:
        raise RuntimeError("Allow 3 GiB free on D: for the installer and rollback copy")
    memory = (ctypes.c_ulonglong * 8)()
    memory[0] = 64
    if not ctypes.windll.kernel32.GlobalMemoryStatusEx(memory) or memory[2] < 1536 * 1024**2:
        raise RuntimeError("Available RAM is below 1.5 GiB")
    installed = safe("installed")
    previous = safe(".local/state/installed-020")
    package = safe("dist/windows/TerraMetricsAI")
    setup = safe("dist/windows/TerraMetricsAI-Setup-x64.exe")
    check_digest(installed / EXE, CURRENT)
    check_digest(previous / EXE, PREVIOUS)
    check_digest(setup, SETUP)
    check_digest(package / EXE, CURRENT)
    run = safe("runs/" + PAIR)
    verify(run)
    observed = [p for p in safe("data/raw").iterdir() if p.is_file()]
    observations = {p: (p.stat().st_size, p.stat().st_mtime_ns) for p in observed}
    protected = [run / "manifest.json"]
    notes = {p: review_contents(p) for p in safe("runtime").glob("*.sqlite") if p.is_file()}
    protected += [p for p in safe("data/quarantine").glob("*/*.xml") if p.is_file()]
    hashes = {p: sha(p) for p in protected}
    # App test mode captures screenshots. Preserve the release captures.
    screenshots = {p: p.read_bytes() for p in safe("docs/images").glob("*.png")}
    lock = QLockFile(str(safe("runtime/desktop.lock")))
    if not lock.tryLock(0):
        raise RuntimeError("Close GeoMeasure before rehearsing lifecycle operations")
    lock.unlock()
    state = safe(".local/state/lifecycle-" + uuid.uuid4().hex)
    state.mkdir()
    original = state / "original-021"
    rollback = state / "rollback-020"
    # A same-volume move makes the manual removal reversible.
    installed.rename(original)
    try:
        assert not installed.exists()
        verify(run)
        print("PASS application-only removal preserved the saved survey run", flush=True)
        shutil.copytree(previous, rollback)
        rollback.rename(installed)
        check_digest(installed / EXE, PREVIOUS)
        run_binary(installed / EXE)
        print("PASS 0.2.0 rollback launched from installed with real inputs", flush=True)
        installed.rename(rollback)

        # Copy a real package entry and truncate this test copy to exercise the checksum guard.
        damaged = state / "damaged-package"
        damaged.mkdir()
        damaged_setup = damaged / setup.name
        shutil.copy2(setup, damaged_setup)
        damaged_payload = damaged / "TerraMetricsAI"
        damaged_payload.mkdir()
        (damaged_payload / EXE).write_bytes((package / EXE).read_bytes()[:-1])
        (damaged_payload / "files.sha256").write_text(f"{CURRENT.upper()}  {EXE}\n", encoding="ascii")
        run_binary(damaged_setup, expected=2)
        assert not installed.exists()
        print("PASS checksum failure prevented activation of damaged package", flush=True)

        run_binary(setup)
        check_digest(installed / EXE, CURRENT)
        manifest = package / "files.sha256"
        for row in manifest.read_text(encoding="utf8").splitlines():
            digest, name = row.split("  ", 1)
            check_digest(safe("installed/" + name), digest.lower())
        run_binary(installed / EXE)
        print("PASS reinstall verified every manifest file and launched 0.2.1", flush=True)
    finally:
        if installed.exists():
            installed.rename(state / "test-installation")
        original.rename(installed)
        for path, content in screenshots.items():
            if path.read_bytes() != content:
                path.write_bytes(content)
    check_digest(installed / EXE, CURRENT)
    assert all(sha(p) == h for p, h in hashes.items())
    assert all(review_contents(p) == records for p, records in notes.items())
    assert all((p.stat().st_size, p.stat().st_mtime_ns) == entry for p, entry in observations.items())
    verify(run)
    print("PASS restored original 0.2.1 install, source inventory, review store, quarantine and run verified")
    print("Local rehearsal artifacts:", state.relative_to(ROOT))

if __name__ == "__main__":
    main()

