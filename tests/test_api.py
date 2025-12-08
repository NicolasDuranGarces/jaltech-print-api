"""
Tests for the Printer API.
Run with: pytest tests/test_api.py -v
"""
import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch, MagicMock

from app.main import app
from app.api import deps

client = TestClient(app)


# =============================================================================
# FIXTURES
# =============================================================================

@pytest.fixture
def mock_printer():
    """Mock printer service."""
    mock_service = MagicMock()
    mock_service.connect.return_value = True
    mock_service.print_text.return_value = True
    mock_service.print_receipt.return_value = True
    mock_service.print_dostintos_receipt.return_value = True
    mock_service.open_cash_drawer.return_value = True
    mock_service.feed_paper.return_value = True
    mock_service.print_barcode.return_value = True
    mock_service.print_qr_code.return_value = True
    mock_service.print_image.return_value = True
    mock_service.print_line.return_value = True
    mock_service.print_test_page.return_value = True
    mock_service.reset.return_value = True
    mock_service.vendor_id = 0x0416
    mock_service.product_id = 0x5011

    with patch.object(deps, 'get_printer_service', return_value=mock_service):
        yield mock_service


@pytest.fixture
def mock_printer_error():
    """Mock printer service with errors."""
    mock_service = MagicMock()
    mock_service.connect.return_value = True
    mock_service.print_text.return_value = False
    mock_service.print_receipt.return_value = False
    mock_service.print_dostintos_receipt.return_value = False
    mock_service.open_cash_drawer.return_value = False
    mock_service.feed_paper.return_value = False
    mock_service.vendor_id = 0x0416
    mock_service.product_id = 0x5011

    with patch.object(deps, 'get_printer_service', return_value=mock_service):
        yield mock_service


# =============================================================================
# TESTS: Root & Health
# =============================================================================

class TestRootEndpoint:
    """Tests for root endpoint."""

    def test_root_returns_200(self):
        response = client.get("/")
        assert response.status_code == 200

    def test_root_contains_message(self):
        response = client.get("/")
        data = response.json()
        assert "message" in data
        assert "Dos Tintos" in data["message"]

    def test_root_contains_docs_url(self):
        response = client.get("/")
        data = response.json()
        assert data["docs"] == "/docs"


class TestHealthEndpoint:
    """Tests for health endpoint."""

    def test_health_returns_200(self):
        response = client.get("/health")
        assert response.status_code == 200

    def test_health_returns_ok_status(self):
        response = client.get("/health")
        data = response.json()
        assert data["status"] == "ok"


# =============================================================================
# TESTS: Printer Status
# =============================================================================

class TestPrinterStatusEndpoint:
    """Tests for printer status endpoint."""

    def test_printer_status_returns_200(self, mock_printer):
        response = client.get("/printer/status")
        assert response.status_code == 200

    def test_printer_status_shows_ids(self, mock_printer):
        response = client.get("/printer/status")
        data = response.json()
        assert "vendor_id" in data
        assert "product_id" in data


# =============================================================================
# TESTS: Print Text
# =============================================================================

class TestPrintTextEndpoint:
    """Tests for print text endpoint."""

    def test_print_text_returns_200(self, mock_printer):
        response = client.post("/print/text", json={"text": "Hello world"})
        assert response.status_code == 200

    def test_print_text_success(self, mock_printer):
        response = client.post("/print/text", json={"text": "Test"})
        data = response.json()
        assert data["success"] is True

    def test_print_text_with_style(self, mock_printer):
        response = client.post("/print/text", json={
            "text": "Test",
            "style": {"bold": True, "align": "center"}
        })
        assert response.status_code == 200

    def test_print_text_missing_text(self):
        response = client.post("/print/text", json={})
        assert response.status_code == 422

    def test_print_text_error(self, mock_printer_error):
        response = client.post("/print/text", json={"text": "Test"})
        assert response.status_code == 500


# =============================================================================
# TESTS: Print Receipt
# =============================================================================

class TestPrintReceiptEndpoint:
    """Tests for print receipt endpoint."""

    def test_print_receipt_returns_200(self, mock_printer):
        response = client.post("/print/receipt", json={
            "items": [{"nombre": "Product", "precio": 1000}]
        })
        assert response.status_code == 200

    def test_print_receipt_full_body(self, mock_printer):
        response = client.post("/print/receipt", json={
            "header": "MY STORE",
            "items": [
                {"nombre": "Coffee", "cantidad": 2, "precio": 3000},
                {"nombre": "Bread", "cantidad": 5, "precio": 500}
            ],
            "footer": "Thanks!",
            "cut": True
        })
        assert response.status_code == 200

    def test_print_receipt_missing_items(self):
        response = client.post("/print/receipt", json={})
        assert response.status_code == 422


# =============================================================================
# TESTS: Dos Tintos Receipt
# =============================================================================

class TestDosTintosReceiptEndpoint:
    """Tests for Dos Tintos receipt endpoint."""

    def test_dostintos_receipt_returns_200(self, mock_printer):
        response = client.post("/print/dostintos", json={
            "items": [{"nombre": "Tinto", "precio": 2000}],
            "order_number": "42"
        })
        assert response.status_code == 200

    def test_dostintos_receipt_full(self, mock_printer):
        response = client.post("/print/dostintos", json={
            "items": [
                {"nombre": "Tinto Especial", "cantidad": 2, "precio": 4000},
                {"nombre": "Cappuccino", "cantidad": 1, "precio": 10000}
            ],
            "order_number": "42",
            "open_cash_drawer": True
        })
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True

    def test_dostintos_receipt_missing_order_number(self):
        response = client.post("/print/dostintos", json={
            "items": [{"nombre": "Test", "precio": 100}]
        })
        assert response.status_code == 422


# =============================================================================
# TESTS: Cash Drawer
# =============================================================================

class TestCashDrawerEndpoint:
    """Tests for cash drawer endpoint."""

    def test_cash_drawer_returns_200(self, mock_printer):
        response = client.post("/cash-drawer/open")
        assert response.status_code == 200

    def test_cash_drawer_success(self, mock_printer):
        response = client.post("/cash-drawer/open")
        data = response.json()
        assert data["success"] is True

    def test_cash_drawer_error(self, mock_printer_error):
        response = client.post("/cash-drawer/open")
        assert response.status_code == 500


# =============================================================================
# TESTS: Feed Paper
# =============================================================================

class TestFeedPaperEndpoint:
    """Tests for feed paper endpoint."""

    def test_feed_returns_200(self, mock_printer):
        response = client.post("/print/feed")
        assert response.status_code == 200

    def test_feed_custom_lines(self, mock_printer):
        response = client.post("/print/feed?lines=5")
        assert response.status_code == 200


# =============================================================================
# TESTS: HTTP Methods
# =============================================================================

class TestWrongHttpMethods:
    """Tests for wrong HTTP methods."""

    def test_root_post_not_allowed(self):
        response = client.post("/")
        assert response.status_code == 405

    def test_health_post_not_allowed(self):
        response = client.post("/health")
        assert response.status_code == 405

    def test_print_text_get_not_allowed(self):
        response = client.get("/print/text")
        assert response.status_code == 405


# =============================================================================
# TESTS: Non-existent Endpoints
# =============================================================================

class TestNonExistentEndpoints:
    """Tests for non-existent endpoints."""

    def test_404_unknown_endpoint(self):
        response = client.get("/unknown")
        assert response.status_code == 404


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
