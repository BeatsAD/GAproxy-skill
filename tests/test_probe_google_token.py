import argparse
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import importlib.util
from pathlib import Path
import shutil
import subprocess
import sys
import threading
import unittest
from unittest.mock import patch


REPO_DIR = Path(__file__).resolve().parents[1]
SKILL_DIR = REPO_DIR / "skills" / "google-desktop-oauth-triage"
SPEC = importlib.util.spec_from_file_location(
    "probe_google_token", SKILL_DIR / "scripts" / "probe_google_token.py"
)
probe_tool = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(probe_tool)


class LocalEndpoint(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        pass

    def do_POST(self):
        data = self.rfile.read(int(self.headers["Content-Length"]))
        self.server.request_data = (self.path, data, self.headers.get("Authorization"))
        self.send_response(400)
        self.end_headers()
        self.wfile.write(b"fixture response body")

    def do_CONNECT(self):
        self.server.connect_target = self.path
        self.send_response(407)
        self.send_header("Proxy-Authenticate", 'Basic realm="local test"')
        self.end_headers()


@contextmanager
def local_endpoint():
    with ThreadingHTTPServer(("127.0.0.1", 0), LocalEndpoint) as server:
        thread = threading.Thread(target=server.serve_forever, kwargs={"poll_interval": 0.01})
        thread.start()
        try:
            yield server
        finally:
            server.shutdown()
            thread.join()


class ProbeTests(unittest.TestCase):
    def test_proxy_requires_loopback_port_and_no_credentials(self):
        self.assertEqual(probe_tool.local_proxy("socks5h://[::1]:1080"), "socks5h://[::1]:1080")
        for value in ("http://192.0.2.1:7897", "http://user:key@localhost:7897", "http://localhost", "http://localhost:0"):
            with self.subTest(value=value), self.assertRaises(argparse.ArgumentTypeError) as error:
                probe_tool.local_proxy(value)
            self.assertNotIn(value, str(error.exception))

    def test_timeout_is_reported_with_curl_exit(self):
        timeout = subprocess.CompletedProcess([], 28, "http=000 proxy_connect=000", "")
        with patch.object(probe_tool.subprocess, "run", return_value=timeout):
            report = probe_tool.probe("curl", "Fixture")
        self.assertIn("http=000 proxy_connect=000 curl_exit=28", report)

    def test_live_loopback_probe_sends_no_credentials_and_discards_body(self):
        curl = shutil.which(probe_tool.CURL_NAME)
        self.assertIsNotNone(curl, "The test runner needs curl")
        with local_endpoint() as endpoint:
            token_url = f"http://127.0.0.1:{endpoint.server_port}/token"
            with patch.object(probe_tool, "TOKEN_URL", token_url):
                output = probe_tool.probe(curl, "Loopback")
            self.assertEqual(endpoint.request_data, ("/token", b"grant_type=authorization_code", None))
        self.assertIn("http=400 proxy_connect=000", output)
        self.assertIn("curl_exit=0", output)
        self.assertNotIn("fixture response body", output)

    def test_live_loopback_proxy_rejection_is_not_target_http_response(self):
        curl = shutil.which(probe_tool.CURL_NAME)
        self.assertIsNotNone(curl, "The test runner needs curl")
        with local_endpoint() as endpoint:
            proxy_url = f"http://127.0.0.1:{endpoint.server_port}"
            output = probe_tool.probe(curl, "Loopback proxy", proxy_url)
            self.assertEqual(endpoint.connect_target, "oauth2.googleapis.com:443")
        self.assertIn("http=000 proxy_connect=407", output)
        self.assertNotIn("curl_exit=0", output)

    def test_legacy_probe_entrypoint_still_loads(self):
        original = REPO_DIR / "scripts" / "probe_google_token.py"
        output = subprocess.check_output([sys.executable, str(original), "--help"], text=True)
        self.assertIn("--proxy", output)


if __name__ == "__main__":
    unittest.main()
