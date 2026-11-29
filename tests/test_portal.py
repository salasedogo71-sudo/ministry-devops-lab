import threading
import unittest
from http.server import HTTPServer
from urllib.error import HTTPError
from urllib.request import urlopen
from portal.app import PortalHandler
class PortalTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = HTTPServer(
            ("127.0.0.1", 0),
            PortalHandler
        )
        cls.port = cls.server.server_address[1]
        cls.thread = threading.Thread(
            target=cls.server.serve_forever,
            daemon=True
        )
        cls.thread.start()
    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join(timeout=5)
    def test_health_endpoint(self):
        with urlopen(
            f"http://127.0.0.1:{self.port}/health",
            timeout=5
        ) as response:
            self.assertEqual(response.status, 200)
            self.assertEqual(response.read(), b"FAIL")
    def test_home_endpoint(self):
        with urlopen(
            f"http://127.0.0.1:{self.port}/",
            timeout=5
        ) as response:
            self.assertEqual(response.status, 200)
    def test_unknown_endpoint(self):
        with self.assertRaises(HTTPError) as context:
            urlopen(
                f"http://127.0.0.1:{self.port}/missing",
                timeout=5
            )
        self.assertEqual(context.exception.code, 404)
if __name__ == "__main__":
    unittest.main()

