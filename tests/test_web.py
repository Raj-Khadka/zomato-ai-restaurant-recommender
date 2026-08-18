"""Tests for Phase 6: Web API."""

from fastapi.testclient import TestClient

from src.web.api import app

client = TestClient(app)


class TestHealthEndpoint:
    def test_health_check(self):
        response = client.get("/api/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "ok"
        assert data["service"] == "zomato-recommender"


class TestCitiesEndpoint:
    def test_get_cities(self):
        response = client.get("/api/cities")
        assert response.status_code == 200
        data = response.json()
        assert "cities" in data
        assert isinstance(data["cities"], list)
        assert len(data["cities"]) > 0
        # Should be sorted alphabetically
        assert data["cities"] == sorted(data["cities"])
        # Check known cities exist
        assert "Bellandur" in data["cities"]
        assert "Indiranagar" in data["cities"]


class TestPriceTiersEndpoint:
    def test_get_price_tiers(self):
        response = client.get("/api/price-tiers")
        assert response.status_code == 200
        data = response.json()
        assert "tiers" in data
        assert isinstance(data["tiers"], list)
        assert len(data["tiers"]) > 0
        # Should include base tiers
        assert 300 in data["tiers"]
        assert 5000 in data["tiers"]
        # Should be sorted
        assert data["tiers"] == sorted(data["tiers"])


class TestRecommendEndpoint:
    def test_valid_request(self):
        response = client.post(
            "/api/recommend",
            json={"city": "Bellandur", "price": 2000, "preferences": "vegetarian", "top_k": 3},
        )
        assert response.status_code == 200
        data = response.json()
        assert data["ok"] is True
        assert "summary" in data
        assert "items" in data
        assert isinstance(data["items"], list)
        assert data["summary"]["city"] == "Bellandur"
        assert data["summary"]["max_price_for_two"] == 2000

    def test_invalid_price(self):
        response = client.post(
            "/api/recommend",
            json={
                "city": "Bellandur",
                "price": 0,
            },
        )
        assert response.status_code == 422

    def test_invalid_negative_price(self):
        response = client.post(
            "/api/recommend",
            json={
                "city": "Bellandur",
                "price": -100,
            },
        )
        assert response.status_code == 422

    def test_missing_city(self):
        response = client.post(
            "/api/recommend",
            json={
                "price": 2000,
            },
        )
        assert response.status_code == 422

    def test_empty_city(self):
        response = client.post(
            "/api/recommend",
            json={
                "city": "",
                "price": 2000,
            },
        )
        assert response.status_code == 422

    def test_price_too_high(self):
        response = client.post(
            "/api/recommend",
            json={
                "city": "Bellandur",
                "price": 100000,
            },
        )
        assert response.status_code == 422

    def test_default_top_k(self):
        response = client.post(
            "/api/recommend",
            json={
                "city": "Bellandur",
                "price": 2000,
            },
        )
        assert response.status_code == 200
        data = response.json()
        assert len(data["items"]) <= 10  # default top_k

    def test_custom_top_k(self):
        response = client.post(
            "/api/recommend", json={"city": "Bellandur", "price": 2000, "top_k": 5}
        )
        assert response.status_code == 200
        data = response.json()
        assert len(data["items"]) <= 5

    def test_response_item_structure(self):
        response = client.post(
            "/api/recommend", json={"city": "Bellandur", "price": 2000, "top_k": 2}
        )
        assert response.status_code == 200
        data = response.json()
        if data["items"]:
            item = data["items"][0]
            assert "name" in item
            assert "rate_numeric" in item
            assert "approx_cost_for_two" in item
            assert "location" in item
            assert "cuisines" in item
            assert "rationale" in item

    def test_empty_result_for_unknown_city(self):
        response = client.post(
            "/api/recommend",
            json={
                "city": "NonExistentCity123",
                "price": 2000,
            },
        )
        assert response.status_code == 200
        data = response.json()
        assert data["ok"] is True
        assert data["items"] == []
        assert "message" in data

    def test_cors_headers(self):
        response = client.options(
            "/api/recommend",
            headers={
                "Origin": "http://localhost:5173",
                "Access-Control-Request-Method": "POST",
            },
        )
        assert response.status_code == 200
        assert "access-control-allow-origin" in response.headers


class TestRootEndpoint:
    def test_root_redirects(self):
        response = client.get("/")
        # Should serve UI or return JSON
        assert response.status_code in (200, 307)