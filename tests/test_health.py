"""Tests for health endpoints."""


class TestHealthEndpoints:
    def test_health_returns_200(self, client):
        resp = client.get("/health")
        assert resp.status_code == 200
        data = resp.json()
        assert "status" in data
        assert "romp_available" in data
        assert "device" in data
        assert "version" in data
        assert data["version"] == "1.0.0"

    def test_health_includes_uptime(self, client):
        resp = client.get("/health")
        data = resp.json()
        assert "uptime_seconds" in data

    def test_liveness_probe(self, client):
        resp = client.get("/health/live")
        assert resp.status_code == 200
        assert resp.json() == {"status": "alive"}

    def test_readiness_probe(self, client):
        resp = client.get("/health/ready")
        assert resp.status_code in (200, 503)
