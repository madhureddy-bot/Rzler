"""Tests for the landing page UI."""


class TestLandingPage:
    def test_root_returns_html(self, client):
        resp = client.get("/")
        assert resp.status_code == 200
        assert "text/html" in resp.headers["content-type"]

    def test_landing_contains_project_name(self, client):
        resp = client.get("/")
        assert "ROMP Body Measurement API" in resp.text

    def test_landing_contains_try_it(self, client):
        resp = client.get("/")
        assert "Try it" in resp.text

    def test_landing_contains_endpoints(self, client):
        resp = client.get("/")
        assert "/measure" in resp.text
        assert "/health" in resp.text
