"""Tests for middleware (correlation ID and timing headers)."""


class TestMiddleware:
    def test_correlation_id_generated(self, client):
        resp = client.get("/health/live")
        assert "X-Correlation-ID" in resp.headers

    def test_correlation_id_echoed(self, client):
        custom_id = "test-corr-12345"
        resp = client.get(
            "/health/live", headers={"X-Correlation-ID": custom_id}
        )
        assert resp.headers["X-Correlation-ID"] == custom_id

    def test_process_time_header(self, client):
        resp = client.get("/health/live")
        assert "X-Process-Time-Ms" in resp.headers
        value = float(resp.headers["X-Process-Time-Ms"])
        assert value >= 0
