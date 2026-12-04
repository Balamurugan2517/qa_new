"""Comprehensive End-to-End API and Testing Engine Test Suite."""
from http.server import BaseHTTPRequestHandler, HTTPServer
import threading
import unittest

from fastapi.testclient import TestClient
from main import app


class _DemoSiteHandler(BaseHTTPRequestHandler):
    """Local mock website serving HTML, robots.txt, and sitemap.xml for E2E testing."""

    def do_GET(self):
        if self.path == "/robots.txt":
            self.send_response(200)
            self.send_header("Content-Type", "text/plain")
            self.end_headers()
            self.wfile.write(b"User-agent: *\nAllow: /\n")
        elif self.path == "/sitemap.xml":
            self.send_response(200)
            self.send_header("Content-Type", "application/xml")
            self.end_headers()
            self.wfile.write(b'<?xml version="1.0"?><urlset><url><loc>http://localhost/</loc></url></urlset>')
        elif self.path == "/":
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Cache-Control", "max-age=60")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.end_headers()
            html = (
                "<!DOCTYPE html><html lang='en'><head>"
                "<title>Demo QA Target</title>"
                "<meta name='description' content='Demo site for UWTP E2E verification'>"
                "<meta name='viewport' content='width=device-width, initial-scale=1'>"
                "<link rel='canonical' href='http://localhost/'>"
                "</head><body><main><h1>Welcome</h1><p>Testing content for UWTP.</p>"
                "<a href='/robots.txt'>Robots</a></main></body></html>"
            )
            self.wfile.write(html.encode("utf-8"))
        else:
            self.send_response(404)
            self.end_headers()

    def do_HEAD(self):
        self.send_response(200)
        self.end_headers()

    def log_message(self, format, *args):
        return  # suppress server logs during tests


class TestUWTPPlatformE2E(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = HTTPServer(("127.0.0.1", 0), _DemoSiteHandler)
        cls.port = cls.server.server_port
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.client_cm = TestClient(app)
        cls.client = cls.client_cm.__enter__()

    @classmethod
    def tearDownClass(cls):
        cls.client_cm.__exit__(None, None, None)
        cls.server.shutdown()
        cls.server.server_close()

    def test_01_health_and_catalogue(self):
        r = self.client.get("/health")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json()["status"], "healthy")

        defs = self.client.get("/api/v1/tests/definitions").json()
        self.assertEqual(len(defs), 73)
        self.assertEqual([d["checklist_number"] for d in defs], list(range(1, 74)))

        profs = self.client.get("/api/v1/tests/profiles").json()
        self.assertEqual(len(profs), 10)

    def test_02_ssrf_and_authorization_gates(self):
        # Localhost blocked by default
        r1 = self.client.post("/api/v1/tests/runs", json={"target_url": "http://127.0.0.1:8000", "authorized": True})
        self.assertEqual(r1.status_code, 403)
        self.assertEqual(r1.json()["error_code"], "ERR-010")

        # Unauthorized blocked
        r2 = self.client.post("/api/v1/tests/runs", json={"target_url": "https://example.com", "authorized": False})
        self.assertEqual(r2.status_code, 403)
        self.assertEqual(r2.json()["error_code"], "ERR-010")

    def test_03_project_crud(self):
        created = self.client.post(
            "/api/v1/projects/",
            json={"name": "E2E Test Project", "description": "Automated E2E", "default_environment": "staging"},
        )
        self.assertEqual(created.status_code, 201)
        pid = created.json()["id"]

        fetched = self.client.get(f"/api/v1/projects/{pid}")
        self.assertEqual(fetched.status_code, 200)
        self.assertEqual(fetched.json()["name"], "E2E Test Project")

        deleted = self.client.delete(f"/api/v1/projects/{pid}")
        self.assertEqual(deleted.status_code, 204)

    def test_04_full_scan_findings_and_reports(self):
        # Run Quick Public Audit against local mock server (explicitly opt-in allow_private_targets for test)
        run_resp = self.client.post(
            "/api/v1/tests/runs",
            json={
                "target_url": f"http://127.0.0.1:{self.port}/",
                "authorized": True,
                "allow_private_targets": True,
                "run_sync": True,
            },
        )
        self.assertEqual(run_resp.status_code, 201)
        run_data = run_resp.json()
        self.assertEqual(run_data["status"], "completed")
        self.assertGreater(run_data["passed_count"], 0)
        self.assertGreater(len(run_data["executions"]), 0)
        run_id = run_data["id"]

        # Verify all 5 report formats including PDF
        for fmt, content_prefix in [
            ("json", b"{"),
            ("markdown", b"# UWTP Audit Report"),
            ("html", b"<!DOCTYPE html>"),
            ("csv", b"ID,Title,Severity"),
            ("pdf", b"%PDF-"),
        ]:
            rep = self.client.get(f"/api/v1/tests/runs/{run_id}/report?format={fmt}")
            self.assertEqual(rep.status_code, 200, f"Report format {fmt} failed")
            self.assertTrue(rep.content.startswith(content_prefix), f"Unexpected content for {fmt}")

        # Verify findings triage if findings exist
        findings = self.client.get(f"/api/v1/tests/findings?run_id={run_id}").json()
        if findings:
            fid = findings[0]["id"]
            upd = self.client.patch(f"/api/v1/tests/findings/{fid}", json={"status": "resolved", "notes": "Fixed in E2E"})
            self.assertEqual(upd.status_code, 200)
            self.assertEqual(upd.json()["status"], "resolved")

        # Verify run comparison endpoint
        cmp_resp = self.client.get(f"/api/v1/tests/runs/{run_id}/compare/{run_id}")
        self.assertEqual(cmp_resp.status_code, 200)
        self.assertEqual(cmp_resp.json()["changes"], [])


if __name__ == "__main__":
    unittest.main(verbosity=2)
