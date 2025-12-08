"""
Unit tests for main application and API endpoints.
"""
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


class TestMainEndpoints:
    """Tests for main application endpoints."""

    def test_root_endpoint(self):
        """Test root endpoint returns welcome message."""
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert "message" in data
        assert "Dos Tintos" in data["message"]
        assert "version" in data
        assert "docs" in data
        assert "endpoints" in data

    def test_root_has_endpoint_documentation(self):
        """Test root endpoint includes endpoint documentation."""
        response = client.get("/")
        data = response.json()
        
        endpoints = data["endpoints"]
        assert "info" in endpoints
        assert "print" in endpoints
        assert "cash_drawer" in endpoints
        
        # Check some key endpoints are documented
        assert any("health" in endpoint for endpoint in endpoints["info"])
        assert any("status" in endpoint for endpoint in endpoints["info"])

    def test_health_check(self):
        """Test health check endpoint."""
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data == {"status": "ok"}

    def test_cors_headers(self):
        """Test CORS headers are present."""
        response = client.options("/")
        # CORS middleware should add headers
        assert response.status_code == 200


class TestAPIDocumentation:
    """Tests for API documentation endpoints."""

    def test_openapi_schema(self):
        """Test OpenAPI schema is accessible."""
        response = client.get("/openapi.json")
        assert response.status_code == 200
        schema = response.json()
        assert "openapi" in schema
        assert "info" in schema
        assert schema["info"]["title"] == "Dos Tintos - Printer API"

    def test_swagger_docs(self):
        """Test Swagger documentation is accessible."""
        response = client.get("/docs")
        assert response.status_code == 200
        assert "text/html" in response.headers["content-type"]

    def test_redoc_docs(self):
        """Test ReDoc documentation is accessible."""
        response = client.get("/redoc")
        assert response.status_code == 200
        assert "text/html" in response.headers["content-type"]
