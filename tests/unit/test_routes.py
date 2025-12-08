"""
Unit tests for printer API routes.
"""
import pytest
from unittest.mock import Mock, patch
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


class TestPrinterRoutes:
    """Tests for printer status and configuration endpoints."""

    @patch("app.api.routes.printer.get_printer_service")
    def test_printer_status_connected(self, mock_get_service):
        """Test printer status when connected."""
        mock_service = Mock()
        mock_service.connect.return_value = True
        mock_service.vendor_id = 0x0416
        mock_service.product_id = 0x5011
        mock_get_service.return_value = mock_service

        response = client.get("/printer/status")
        
        assert response.status_code == 200
        data = response.json()
        assert data["connected"] is True
        assert "vendor_id" in data
        assert "product_id" in data

    @patch("app.api.routes.printer.get_printer_service")
    def test_printer_status_disconnected(self, mock_get_service):
        """Test printer status when disconnected."""
        mock_service = Mock()
        mock_service.connect.return_value = False
        mock_service.vendor_id = 0x0416
        mock_service.product_id = 0x5011
        mock_get_service.return_value = mock_service

        response = client.get("/printer/status")
        
        assert response.status_code == 200
        data = response.json()
        assert data["connected"] is False

    @patch("app.api.routes.printer.find_usb_printers")
    def test_list_usb_devices_success(self, mock_find):
        """Test listing USB devices successfully."""
        mock_find.return_value = [
            {"vendor_id": "0x0416", "product_id": "0x5011", "name": "Test Printer"}
        ]

        response = client.get("/printer/usb-devices")
        
        assert response.status_code == 200
        data = response.json()
        assert "devices" in data
       assert len(data["devices"]) > 0

    @patch("app.api.routes.printer.find_usb_printers")
    def test_list_usb_devices_error(self, mock_find):
        """Test listing USB devices with error."""
        mock_find.side_effect = Exception("USB error")

        response = client.get("/printer/usb-devices")
        
        assert response.status_code == 500
        assert "USB error" in response.json()["detail"]

    @patch("app.api.routes.printer.reset_printer_service")
    def test_configure_printer_success(self, mock_reset):
        """Test configuring printer with valid IDs."""
        mock_service = Mock()
        mock_service.connect.return_value = True
        mock_reset.return_value = mock_service

        response = client.post(
            "/printer/config",
            json={"vendor_id": "0x1234", "product_id": "0x5678"}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert data["vendor_id"] == "0x1234"
        assert data["product_id"] == "0x5678"

    def test_configure_printer_invalid_hex(self):
        """Test configuring printer with invalid hex values."""
        response = client.post(
            "/printer/config",
            json={"vendor_id": "INVALID", "product_id": "0x5678"}
        )
        
        assert response.status_code == 400
        assert "Invalid IDs" in response.json()["detail"]

    @patch("app.api.routes.printer.get_printer_service")
    def test_reset_printer_success(self, mock_get_service):
        """Test resetting printer successfully."""
        mock_service = Mock()
        mock_service.reset.return_value = True
        mock_get_service.return_value = mock_service

        response = client.post("/printer/reset")
        
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert "message" in data

    @patch("app.api.routes.printer.get_printer_service")
    def test_reset_printer_failure(self, mock_get_service):
        """Test resetting printer with failure."""
        mock_service = Mock()
        mock_service.reset.return_value = False
        mock_get_service.return_value = mock_service

        response = client.post("/printer/reset")
        
        assert response.status_code == 500
        assert "Error resetting printer" in response.json()["detail"]


class TestCashDrawerRoutes:
    """Tests for cash drawer endpoints."""

    @patch("app.api.routes.cash_drawer.get_printer_service")
    def test_open_cash_drawer_success(self, mock_get_service):
        """Test opening cash drawer successfully."""
        mock_service = Mock()
        mock_service.open_cash_drawer.return_value = True
        mock_get_service.return_value = mock_service

        response = client.post("/cash-drawer/open")
        
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True

    @patch("app.api.routes.cash_drawer.get_printer_service")
    def test_open_cash_drawer_with_custom_params(self, mock_get_service):
        """Test opening cash drawer with custom parameters."""
        mock_service = Mock()
        mock_service.open_cash_drawer.return_value = True
        mock_get_service.return_value = mock_service

        response = client.post(
            "/cash-drawer/open",
            json={"pin": 5, "on_time": 50, "off_time": 200}
        )
        
        assert response.status_code == 200

    @patch("app.api.routes.cash_drawer.get_printer_service")
    def test_open_cash_drawer_failure(self, mock_get_service):
        """Test opening cash drawer with failure."""
        mock_service = Mock()
        mock_service.open_cash_drawer.return_value = False
        mock_get_service.return_value = mock_service

        response = client.post("/cash-drawer/open")
        
        assert response.status_code == 500
