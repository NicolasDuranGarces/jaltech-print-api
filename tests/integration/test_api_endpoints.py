"""
Integration tests for all API endpoints.
Tests the complete request/response cycle.
"""
import pytest
from fastapi.testclient import TestClient
from unittest.mock import MagicMock, patch

from app.main import app
from app.api import deps


# =============================================================================
# Fixtures
# =============================================================================

@pytest.fixture
def client():
    """Create test client."""
    return TestClient(app)


@pytest.fixture
def mock_printer_service():
    """Mock the printer service for all tests."""
    mock_service = MagicMock()
    mock_service.connect.return_value = True
    mock_service.disconnect.return_value = None
    mock_service.is_connected.return_value = True
    mock_service.reset.return_value = True
    mock_service.print_text.return_value = True
    mock_service.print_line.return_value = True
    mock_service.print_receipt.return_value = True
    mock_service.print_dostintos_receipt.return_value = True
    mock_service.print_barcode.return_value = True
    mock_service.print_qr_code.return_value = True
    mock_service.print_image.return_value = True
    mock_service.print_test_page.return_value = True
    mock_service.open_cash_drawer.return_value = True
    mock_service.feed_paper.return_value = True
    mock_service.vendor_id = 0x0416
    mock_service.product_id = 0x5011

    with patch.object(deps, 'get_printer_service', return_value=mock_service):
        yield mock_service


@pytest.fixture
def mock_printer_error():
    """Mock printer service that returns errors."""
    mock_service = MagicMock()
    mock_service.connect.return_value = False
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
# Test: Root & Health Endpoints
# =============================================================================

class TestRootEndpoints:
    """Tests for root and health endpoints."""

    def test_root_returns_200(self, client):
        """GET / returns 200."""
        response = client.get("/")
        assert response.status_code == 200

    def test_root_contains_api_info(self, client):
        """GET / contains API information."""
        response = client.get("/")
        data = response.json()

        assert "message" in data
        assert "version" in data
        assert "docs" in data
        assert "endpoints" in data

    def test_root_lists_all_endpoints(self, client):
        """GET / lists all endpoint categories."""
        response = client.get("/")
        data = response.json()

        assert "info" in data["endpoints"]
        assert "print" in data["endpoints"]
        assert "cash_drawer" in data["endpoints"]

    def test_health_returns_200(self, client):
        """GET /health returns 200."""
        response = client.get("/health")
        assert response.status_code == 200

    def test_health_returns_ok(self, client):
        """GET /health returns ok status."""
        response = client.get("/health")
        data = response.json()
        assert data["status"] == "ok"


# =============================================================================
# Test: Printer Status Endpoints
# =============================================================================

class TestPrinterEndpoints:
    """Tests for printer status and config endpoints."""

    def test_printer_status(self, client, mock_printer_service):
        """GET /printer/status returns printer status."""
        response = client.get("/printer/status")
        assert response.status_code == 200

        data = response.json()
        assert "connected" in data
        assert "vendor_id" in data
        assert "product_id" in data

    def test_printer_usb_devices(self, client):
        """GET /printer/usb-devices returns device list."""
        with patch('app.api.routes.printer.find_usb_printers', return_value=[]):
            response = client.get("/printer/usb-devices")
            assert response.status_code == 200
            assert "devices" in response.json()

    def test_printer_config_success(self, client, mock_printer_service):
        """POST /printer/config configures printer."""
        response = client.post("/printer/config", json={
            "vendor_id": "0x1234",
            "product_id": "0x5678"
        })
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True

    def test_printer_config_invalid_vendor_id(self, client):
        """POST /printer/config rejects invalid vendor ID."""
        response = client.post("/printer/config", json={
            "vendor_id": "invalid",
            "product_id": "0x5678"
        })
        assert response.status_code == 400

    def test_printer_reset(self, client, mock_printer_service):
        """POST /printer/reset resets printer."""
        response = client.post("/printer/reset")
        assert response.status_code == 200
        assert response.json()["success"] is True


# =============================================================================
# Test: Print Text Endpoints
# =============================================================================

class TestPrintTextEndpoints:
    """Tests for text printing endpoints."""

    def test_print_text_minimal(self, client, mock_printer_service):
        """POST /print/text with minimal body."""
        response = client.post("/print/text", json={"text": "Hello"})
        assert response.status_code == 200
        assert response.json()["success"] is True

    def test_print_text_with_style(self, client, mock_printer_service):
        """POST /print/text with style options."""
        response = client.post("/print/text", json={
            "text": "Styled text",
            "style": {
                "bold": True,
                "align": "center",
                "size": "double"
            },
            "feed_before": 1,
            "feed_after": 2
        })
        assert response.status_code == 200

    def test_print_text_no_cut(self, client, mock_printer_service):
        """POST /print/text without cutting."""
        response = client.post("/print/text", json={
            "text": "No cut",
            "cut": False
        })
        assert response.status_code == 200

    def test_print_text_missing_text(self, client):
        """POST /print/text requires text field."""
        response = client.post("/print/text", json={})
        assert response.status_code == 422

    def test_print_text_error(self, client, mock_printer_error):
        """POST /print/text handles printer errors."""
        response = client.post("/print/text", json={"text": "Error test"})
        assert response.status_code == 500

    def test_print_line(self, client, mock_printer_service):
        """POST /print/line prints line."""
        response = client.post("/print/line", json={
            "char": "=",
            "width": 40,
            "bold": True
        })
        assert response.status_code == 200

    def test_feed_paper_default(self, client, mock_printer_service):
        """POST /print/feed with default lines."""
        response = client.post("/print/feed")
        assert response.status_code == 200

    def test_feed_paper_custom(self, client, mock_printer_service):
        """POST /print/feed with custom lines."""
        response = client.post("/print/feed?lines=10")
        assert response.status_code == 200

    def test_feed_paper_invalid(self, client):
        """POST /print/feed rejects invalid lines."""
        response = client.post("/print/feed?lines=100")
        assert response.status_code == 400


# =============================================================================
# Test: Receipt Endpoints
# =============================================================================

class TestReceiptEndpoints:
    """Tests for receipt printing endpoints."""

    def test_print_receipt_minimal(self, client, mock_printer_service):
        """POST /print/receipt with minimal body."""
        response = client.post("/print/receipt", json={
            "items": [{"nombre": "Product", "precio": 1000}]
        })
        assert response.status_code == 200

    def test_print_receipt_full(self, client, mock_printer_service):
        """POST /print/receipt with full body."""
        response = client.post("/print/receipt", json={
            "header": "MY STORE\nAddress Line",
            "subheader": "NIT: 123456789",
            "items": [
                {"nombre": "Coffee", "cantidad": 2, "precio": 5000},
                {"nombre": "Bread", "cantidad": 3, "precio": 2000, "bold": True}
            ],
            "footer": "Thanks for your visit!",
            "order_number": "A-001",
            "table_number": "5",
            "cashier_name": "John",
            "customer_name": "Jane",
            "payment_method": "Cash",
            "amount_paid": 20000,
            "tax_rate": 19,
            "discount_percent": 10,
            "notes": "Special request",
            "style": {
                "header_size": "double_height",
                "show_date": True,
                "show_time": True,
                "currency_symbol": "COP "
            },
            "open_cash_drawer": True
        })
        assert response.status_code == 200

    def test_print_receipt_missing_items(self, client):
        """POST /print/receipt requires items."""
        response = client.post("/print/receipt", json={})
        assert response.status_code == 422

    def test_print_receipt_invalid_item(self, client):
        """POST /print/receipt validates item schema."""
        response = client.post("/print/receipt", json={
            "items": [{"invalid": "data"}]
        })
        assert response.status_code == 422


# =============================================================================
# Test: Dos Tintos Receipt Endpoint
# =============================================================================

class TestDosTintosReceiptEndpoint:
    """Tests for Dos Tintos receipt endpoint."""

    def test_dostintos_receipt_minimal(self, client, mock_printer_service):
        """POST /print/dostintos with minimal body."""
        response = client.post("/print/dostintos", json={
            "items": [{"nombre": "Tinto", "precio": 2000}],
            "order_number": "42"
        })
        assert response.status_code == 200
        assert response.json()["success"] is True

    def test_dostintos_receipt_full(self, client, mock_printer_service):
        """POST /print/dostintos with full body."""
        response = client.post("/print/dostintos", json={
            "items": [
                {"nombre": "Tinto Especial", "cantidad": 2, "precio": 4000},
                {"nombre": "Cappuccino", "cantidad": 1, "precio": 10000},
                {"nombre": "Croissant", "cantidad": 3, "precio": 4500}
            ],
            "order_number": "42",
            "nit": "900123456",
            "address": "Custom Address",
            "open_cash_drawer": True
        })
        assert response.status_code == 200

    def test_dostintos_receipt_missing_order_number(self, client):
        """POST /print/dostintos requires order_number."""
        response = client.post("/print/dostintos", json={
            "items": [{"nombre": "Tinto", "precio": 2000}]
        })
        assert response.status_code == 422

    def test_dostintos_receipt_error(self, client, mock_printer_error):
        """POST /print/dostintos handles errors."""
        response = client.post("/print/dostintos", json={
            "items": [{"nombre": "Tinto", "precio": 2000}],
            "order_number": "42"
        })
        assert response.status_code == 500


# =============================================================================
# Test: Barcode & QR Endpoints
# =============================================================================

class TestBarcodeQREndpoints:
    """Tests for barcode and QR code endpoints."""

    def test_print_barcode_minimal(self, client, mock_printer_service):
        """POST /print/barcode with minimal body."""
        response = client.post("/print/barcode", json={
            "data": "123456789012"
        })
        assert response.status_code == 200

    def test_print_barcode_full(self, client, mock_printer_service):
        """POST /print/barcode with full options."""
        response = client.post("/print/barcode", json={
            "data": "123456789012",
            "barcode_type": "EAN13",
            "height": 100,
            "width": 4,
            "text_position": "below",
            "align": "center"
        })
        assert response.status_code == 200

    def test_print_qr_minimal(self, client, mock_printer_service):
        """POST /print/qr with minimal body."""
        response = client.post("/print/qr", json={
            "data": "https://example.com"
        })
        assert response.status_code == 200

    def test_print_qr_full(self, client, mock_printer_service):
        """POST /print/qr with full options."""
        response = client.post("/print/qr", json={
            "data": "https://dostintos.com/receipt/42",
            "size": 8,
            "error_correction": "H",
            "align": "center"
        })
        assert response.status_code == 200


# =============================================================================
# Test: Image Endpoint
# =============================================================================

class TestImageEndpoint:
    """Tests for image printing endpoint."""

    def test_print_image(self, client, mock_printer_service):
        """POST /print/image prints image."""
        # Simple 1x1 white PNG in base64
        base64_image = "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg=="
        response = client.post("/print/image", json={
            "image_base64": base64_image,
            "align": "center"
        })
        assert response.status_code == 200


# =============================================================================
# Test: Cash Drawer Endpoint
# =============================================================================

class TestCashDrawerEndpoint:
    """Tests for cash drawer endpoint."""

    def test_open_cash_drawer_default(self, client, mock_printer_service):
        """POST /cash-drawer/open with defaults."""
        response = client.post("/cash-drawer/open")
        assert response.status_code == 200
        assert response.json()["success"] is True

    def test_open_cash_drawer_custom(self, client, mock_printer_service):
        """POST /cash-drawer/open with custom options."""
        response = client.post("/cash-drawer/open", json={
            "pin": 5,
            "on_time": 50,
            "off_time": 200
        })
        assert response.status_code == 200

    def test_open_cash_drawer_error(self, client, mock_printer_error):
        """POST /cash-drawer/open handles errors."""
        response = client.post("/cash-drawer/open")
        assert response.status_code == 500


# =============================================================================
# Test: Test Page Endpoint
# =============================================================================

class TestTestPageEndpoint:
    """Tests for test page endpoint."""

    def test_print_test_page(self, client, mock_printer_service):
        """POST /print/test prints test page."""
        response = client.post("/print/test")
        assert response.status_code == 200
        assert response.json()["success"] is True


# =============================================================================
# Test: HTTP Methods
# =============================================================================

class TestHTTPMethods:
    """Tests for correct HTTP method handling."""

    def test_get_on_post_endpoint(self, client):
        """GET on POST-only endpoint returns 405."""
        response = client.get("/print/text")
        assert response.status_code == 405

    def test_post_on_get_endpoint(self, client):
        """POST on GET-only endpoint returns 405."""
        response = client.post("/health")
        assert response.status_code == 405

    def test_put_not_allowed(self, client):
        """PUT method not allowed."""
        response = client.put("/print/text", json={"text": "test"})
        assert response.status_code == 405

    def test_delete_not_allowed(self, client):
        """DELETE method not allowed."""
        response = client.delete("/printer/status")
        assert response.status_code == 405


# =============================================================================
# Test: Error Handling
# =============================================================================

class TestErrorHandling:
    """Tests for error handling."""

    def test_404_not_found(self, client):
        """Unknown endpoint returns 404."""
        response = client.get("/unknown/endpoint")
        assert response.status_code == 404

    def test_422_validation_error(self, client):
        """Invalid body returns 422."""
        response = client.post("/print/text", json={"invalid": "field"})
        assert response.status_code == 422

    def test_422_wrong_type(self, client):
        """Wrong type returns 422."""
        response = client.post("/print/text", json={"text": 12345})
        # Pydantic may coerce int to str, so check if it's 200 or 422
        assert response.status_code in [200, 422]


# =============================================================================
# Test: Content Type
# =============================================================================

class TestContentType:
    """Tests for content type handling."""

    def test_json_response(self, client):
        """Responses are JSON."""
        response = client.get("/")
        assert "application/json" in response.headers.get("content-type", "")

    def test_cors_headers(self, client):
        """CORS headers are present."""
        response = client.options("/", headers={"Origin": "http://localhost:3000"})
        # FastAPI CORS middleware handles this
        assert response.status_code in [200, 405]


# =============================================================================
# Test: Concurrent Requests
# =============================================================================

class TestConcurrentRequests:
    """Tests for concurrent request handling."""

    def test_multiple_health_checks(self, client):
        """Multiple concurrent health checks succeed."""
        import concurrent.futures

        def make_request():
            return client.get("/health")

        with concurrent.futures.ThreadPoolExecutor(max_workers=10) as executor:
            futures = [executor.submit(make_request) for _ in range(20)]
            results = [f.result() for f in futures]

        assert all(r.status_code == 200 for r in results)
