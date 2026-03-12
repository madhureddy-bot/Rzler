"""Tests for measurement endpoints."""

import io


class TestMeasureEndpointValidation:
    def test_measure_requires_input(self, client):
        resp = client.post("/measure")
        assert resp.status_code in (400, 422)

    def test_measure_json_invalid_url(self, client):
        resp = client.post(
            "/measure",
            json={"image_url": "not-a-url", "target_height_cm": 176},
        )
        assert resp.status_code in (400, 422)

    def test_measure_json_height_too_low(self, client):
        resp = client.post(
            "/measure",
            json={
                "image_url": "https://example.com/person.jpg",
                "target_height_cm": 5,
            },
        )
        assert resp.status_code in (400, 422)

    def test_measure_json_height_too_high(self, client):
        resp = client.post(
            "/measure",
            json={
                "image_url": "https://example.com/person.jpg",
                "target_height_cm": 500,
            },
        )
        assert resp.status_code in (400, 422)

    def test_measure_upload_no_height(self, client):
        fake = io.BytesIO(b"\x89PNG\r\n\x1a\n" + b"\x00" * 100)
        resp = client.post(
            "/measure",
            files={"image": ("test.png", fake, "image/png")},
        )
        assert resp.status_code == 400

    def test_measure_upload_non_image(self, client):
        fake = io.BytesIO(b"not an image")
        resp = client.post(
            "/measure",
            files={"image": ("test.txt", fake, "text/plain")},
            data={"target_height_cm": "176"},
        )
        assert resp.status_code == 400


class TestBatchEndpointValidation:
    def test_batch_empty_items(self, client):
        resp = client.post("/measure/batch", json={"items": []})
        assert resp.status_code == 422

    def test_batch_too_many_items(self, client):
        items = [
            {"image_url": f"https://example.com/{i}.jpg", "target_height_cm": 176}
            for i in range(11)
        ]
        resp = client.post("/measure/batch", json={"items": items})
        assert resp.status_code == 422


class TestInfoEndpoint:
    def test_info_returns_measurements(self, client):
        resp = client.get("/info")
        assert resp.status_code == 200
        data = resp.json()
        assert "name" in data
        assert "version" in data
        assert "available_measurements" in data
        assert len(data["available_measurements"]) > 0

    def test_info_measurement_has_fields(self, client):
        resp = client.get("/info")
        m = resp.json()["available_measurements"][0]
        assert "name" in m
        assert "type" in m
        assert "description" in m
