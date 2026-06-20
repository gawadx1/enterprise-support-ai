"""Tests for the FastAPI endpoints using TestClient."""

from typing import Any, Dict

import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture
def client() -> TestClient:
    return TestClient(app)


class TestHealthEndpoint:
    """Test suite for the /health endpoint."""

    def test_health_returns_200(self, client: TestClient) -> None:
        response = client.get("/health")
        assert response.status_code == 200

    def test_health_response_structure(self, client: TestClient) -> None:
        response = client.get("/health")
        data = response.json()
        assert "status" in data
        assert "model" in data
        assert "knowledge_bases" in data
        assert "active_sessions" in data

    def test_health_status(self, client: TestClient) -> None:
        response = client.get("/health")
        assert response.json()["status"] == "healthy"


class TestTicketEndpoint:
    """Test suite for the /create-ticket endpoint."""

    def test_create_ticket_success(self, client: TestClient) -> None:
        response = client.post("/create-ticket", json={"issue": "Test issue"})
        assert response.status_code == 200
        data = response.json()
        assert "ticket_id" in data
        assert data["status"] == "created"

    def test_create_ticket_empty_issue_returns_422(self, client: TestClient) -> None:
        response = client.post("/create-ticket", json={"issue": ""})
        assert response.status_code == 422

    def test_create_ticket_missing_field_returns_422(self, client: TestClient) -> None:
        response = client.post("/create-ticket", json={})
        assert response.status_code == 422


class TestWarrantyEndpoint:
    """Test suite for the /check-warranty endpoint."""

    def test_warranty_known_product(self, client: TestClient) -> None:
        response = client.post("/check-warranty", json={"product_name": "Galaxy S25"})
        assert response.status_code == 200
        data = response.json()
        assert data["product"] == "Galaxy S25"
        assert "warranty_info" in data

    def test_warranty_unknown_product(self, client: TestClient) -> None:
        response = client.post("/check-warranty", json={"product_name": "Unknown"})
        assert response.status_code == 200
        assert "Standard" in response.json()["warranty_info"]

    def test_warranty_empty_name_returns_422(self, client: TestClient) -> None:
        response = client.post("/check-warranty", json={"product_name": ""})
        assert response.status_code == 422


class TestClearSessionEndpoint:
    """Test suite for the /clear-session endpoint."""

    def test_clear_session_success(self, client: TestClient) -> None:
        response = client.post("/clear-session", json={"session_id": "test-session"})
        assert response.status_code == 200
        assert response.json()["status"] == "cleared"

    def test_clear_session_empty_id_returns_422(self, client: TestClient) -> None:
        response = client.post("/clear-session", json={"session_id": ""})
        assert response.status_code == 422


class TestAdminStatsEndpoint:
    """Test suite for the /admin/stats endpoint."""

    def test_admin_stats_returns_200(self, client: TestClient) -> None:
        response = client.get("/admin/stats")
        assert response.status_code == 200

    def test_admin_stats_structure(self, client: TestClient) -> None:
        response = client.get("/admin/stats")
        data = response.json()
        assert "total_conversations" in data
        assert "active_sessions" in data
        assert "sessions" in data
        assert "knowledge_bases" in data
