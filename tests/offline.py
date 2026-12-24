"""Run real survey interactions with a network-denying WebEngine profile."""
from pilot import safe
from pathlib import Path
import runpy
from PySide6.QtWebEngineCore import QWebEngineProfile, QWebEngineUrlRequestInterceptor
from PySide6 import QtWebEngineCore

network_requests = []

class OfflineRequests(QWebEngineUrlRequestInterceptor):
    def interceptRequest(self, request):
        scheme = request.requestUrl().scheme()
        if scheme not in ("file", "data", "blob", "about"):
            network_requests.append(scheme)
            request.block(True)

class OfflineProfile(QWebEngineProfile):
    def __init__(self, *args):
        super().__init__(*args)
        self.interceptor = OfflineRequests(self)
        self.setUrlRequestInterceptor(self.interceptor)

QtWebEngineCore.QWebEngineProfile = OfflineProfile
try:
    runpy.run_path(str(safe("tests/interaction.py")), run_name="__main__")
except SystemExit as exit_status:
    if network_requests: print("Requested external schemes", network_requests)
    if exit_status.code:
        raise
if network_requests:
    raise SystemExit(f"Unexpected network schemes: {network_requests}")
print("PASS no external requests during real viewer interaction")

