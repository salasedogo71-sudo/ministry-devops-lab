"""CR-001 : la banniere affiche le texte approuve et /health reste OK."""
import importlib.util
import threading
import unittest
import urllib.request
from http.server import HTTPServer
from pathlib import Path

APP = Path(__file__).resolve().parents[1] / "portal" / "app.py"
_spec = importlib.util.spec_from_file_location("portal_app_cr001", APP)
app = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(app)

EXPECTED_BANNER = b"Premiere modification du projet groupe 5"


def _get(path):
    server = HTTPServer(("127.0.0.1", 0), app.PortalHandler)
    thread = threading.Thread(target=server.handle_request, daemon=True)
    thread.start()
    try:
        url = f"http://127.0.0.1:{server.server_port}{path}"
        with urllib.request.urlopen(url, timeout=5) as response:
            return response.status, response.read()
    finally:
        thread.join(5)
        server.server_close()


class TestCR001(unittest.TestCase):
    def test_cr001_banner(self):
        self.assertEqual(_get("/"), (200, EXPECTED_BANNER))

    def test_health_unchanged(self):
        self.assertEqual(_get("/health"), (200, b"OK"))


if __name__ == "__main__":
    unittest.main()
