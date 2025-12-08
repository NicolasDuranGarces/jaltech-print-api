"""
Unit tests for PrinterService.
Tests the printer service in isolation with mocked USB connections.
"""
import pytest
from unittest.mock import MagicMock, patch, PropertyMock
from datetime import datetime

from app.services.printer import PrinterService, find_usb_printers


# =============================================================================
# Fixtures
# =============================================================================

@pytest.fixture
def printer_service():
    """Create a PrinterService instance."""
    return PrinterService(vendor_id=0x0416, product_id=0x5011)


@pytest.fixture
def mock_usb_printer():
    """Mock the escpos Usb printer."""
    with patch('app.services.printer.Usb') as mock_usb:
        mock_printer = MagicMock()
        mock_usb.return_value = mock_printer
        yield mock_printer


@pytest.fixture
def connected_printer(printer_service, mock_usb_printer):
    """Return a connected printer service."""
    printer_service.connect()
    return printer_service


# =============================================================================
# Test: Initialization
# =============================================================================

class TestPrinterServiceInit:
    """Tests for PrinterService initialization."""

    def test_init_with_defaults(self):
        """Test initialization with default values."""
        service = PrinterService()
        assert service.vendor_id == 0x0416
        assert service.product_id == 0x5011
        assert service.in_ep == 0x81
        assert service.out_ep == 0x03
        assert service.printer is None

    def test_init_with_custom_ids(self):
        """Test initialization with custom USB IDs."""
        service = PrinterService(vendor_id=0x1234, product_id=0x5678)
        assert service.vendor_id == 0x1234
        assert service.product_id == 0x5678

    def test_init_with_custom_endpoints(self):
        """Test initialization with custom endpoints."""
        service = PrinterService(in_ep=0x82, out_ep=0x04)
        assert service.in_ep == 0x82
        assert service.out_ep == 0x04


# =============================================================================
# Test: Connection Management
# =============================================================================

class TestConnectionManagement:
    """Tests for connection management."""

    def test_connect_success(self, printer_service, mock_usb_printer):
        """Test successful connection."""
        result = printer_service.connect()
        assert result is True
        assert printer_service.printer is not None

    def test_connect_failure(self, printer_service):
        """Test connection failure."""
        with patch('app.services.printer.Usb', side_effect=Exception("USB Error")):
            result = printer_service.connect()
            assert result is False
            assert printer_service.printer is None

    def test_disconnect(self, connected_printer):
        """Test disconnect."""
        connected_printer.disconnect()
        assert connected_printer.printer is None

    def test_disconnect_handles_close_error(self, connected_printer):
        """Test disconnect handles close errors gracefully."""
        connected_printer.printer.close.side_effect = Exception("Close error")
        connected_printer.disconnect()  # Should not raise
        assert connected_printer.printer is None

    def test_is_connected_true(self, connected_printer):
        """Test is_connected returns True when connected."""
        assert connected_printer.is_connected() is True

    def test_is_connected_false(self, printer_service):
        """Test is_connected returns False when not connected."""
        assert printer_service.is_connected() is False

    def test_reset_success(self, connected_printer):
        """Test reset sends correct command."""
        result = connected_printer.reset()
        assert result is True
        connected_printer.printer._raw.assert_called_with(b'\x1b\x40')

    def test_reset_auto_connects(self, printer_service, mock_usb_printer):
        """Test reset auto-connects if not connected."""
        result = printer_service.reset()
        assert result is True


# =============================================================================
# Test: Style Application
# =============================================================================

class TestStyleApplication:
    """Tests for style application."""

    def test_apply_style_bold(self, connected_printer):
        """Test applying bold style."""
        connected_printer._apply_style({'bold': True})
        connected_printer.printer.set.assert_called()

    def test_apply_style_underline(self, connected_printer):
        """Test applying underline style."""
        connected_printer._apply_style({'underline': True})
        # Should call _raw with underline command
        calls = [call[0][0] for call in connected_printer.printer._raw.call_args_list]
        assert b'\x1b\x2d\x01' in calls

    def test_apply_style_inverted(self, connected_printer):
        """Test applying inverted style."""
        connected_printer._apply_style({'inverted': True})
        calls = [call[0][0] for call in connected_printer.printer._raw.call_args_list]
        assert b'\x1d\x42\x01' in calls

    def test_apply_style_double_height(self, connected_printer):
        """Test applying double height size."""
        connected_printer._apply_style({'size': 'double_height'})
        calls = [call[0][0] for call in connected_printer.printer._raw.call_args_list]
        assert b'\x1d\x21\x01' in calls

    def test_apply_style_double_width(self, connected_printer):
        """Test applying double width size."""
        connected_printer._apply_style({'size': 'double_width'})
        calls = [call[0][0] for call in connected_printer.printer._raw.call_args_list]
        assert b'\x1d\x21\x10' in calls

    def test_apply_style_double(self, connected_printer):
        """Test applying double size (width and height)."""
        connected_printer._apply_style({'size': 'double'})
        calls = [call[0][0] for call in connected_printer.printer._raw.call_args_list]
        assert b'\x1d\x21\x11' in calls

    def test_apply_style_font_b(self, connected_printer):
        """Test applying font B."""
        connected_printer._apply_style({'font': 'b'})
        calls = [call[0][0] for call in connected_printer.printer._raw.call_args_list]
        assert b'\x1b\x4d\x01' in calls

    def test_reset_style(self, connected_printer):
        """Test resetting style."""
        connected_printer._reset_style()
        connected_printer.printer.set.assert_called_with(align='left', bold=False)

    def test_apply_style_none(self, connected_printer):
        """Test apply_style with None doesn't crash."""
        connected_printer._apply_style(None)  # Should not raise


# =============================================================================
# Test: Text Printing
# =============================================================================

class TestTextPrinting:
    """Tests for text printing."""

    def test_print_text_simple(self, connected_printer):
        """Test simple text printing."""
        result = connected_printer.print_text("Hello World")
        assert result is True
        connected_printer.printer.text.assert_called()
        connected_printer.printer.cut.assert_called_once()

    def test_print_text_no_cut(self, connected_printer):
        """Test printing without cut."""
        result = connected_printer.print_text("Hello", cut=False)
        assert result is True
        connected_printer.printer.cut.assert_not_called()

    def test_print_text_with_style(self, connected_printer):
        """Test printing with style."""
        result = connected_printer.print_text(
            "Bold text",
            style={'bold': True, 'align': 'center'}
        )
        assert result is True

    def test_print_text_with_feed_before(self, connected_printer):
        """Test printing with feed before."""
        result = connected_printer.print_text("Text", feed_before=3)
        assert result is True
        # Should have called text with newlines
        calls = [str(call) for call in connected_printer.printer.text.call_args_list]
        assert any('\n\n\n' in str(call) for call in calls)

    def test_print_text_with_feed_after(self, connected_printer):
        """Test printing with feed after."""
        result = connected_printer.print_text("Text", feed_after=2)
        assert result is True

    def test_print_text_auto_connects(self, printer_service, mock_usb_printer):
        """Test print_text auto-connects."""
        result = printer_service.print_text("Auto connect test")
        assert result is True

    def test_print_text_handles_error(self, connected_printer):
        """Test print_text handles errors."""
        connected_printer.printer.text.side_effect = Exception("Print error")
        result = connected_printer.print_text("Error test")
        assert result is False

    def test_print_line_simple(self, connected_printer):
        """Test printing simple line."""
        result = connected_printer.print_line()
        assert result is True

    def test_print_line_custom(self, connected_printer):
        """Test printing custom line."""
        result = connected_printer.print_line(char='=', width=40, bold=True)
        assert result is True

    def test_feed_paper(self, connected_printer):
        """Test paper feed."""
        result = connected_printer.feed_paper(5)
        assert result is True


# =============================================================================
# Test: Receipt Printing
# =============================================================================

class TestReceiptPrinting:
    """Tests for receipt printing."""

    def test_print_receipt_minimal(self, connected_printer):
        """Test printing minimal receipt."""
        result = connected_printer.print_receipt(
            header="TEST",
            items=[{"nombre": "Item", "precio": 1000}]
        )
        assert result is True
        connected_printer.printer.cut.assert_called()

    def test_print_receipt_full(self, connected_printer):
        """Test printing full receipt with all options."""
        result = connected_printer.print_receipt(
            header="MY STORE",
            subheader="Best prices!",
            items=[
                {"nombre": "Product A", "cantidad": 2, "precio": 5000},
                {"nombre": "Product B", "cantidad": 1, "precio": 3000, "bold": True},
            ],
            footer="Thanks!",
            style={
                'show_date': True,
                'show_time': True,
                'currency_symbol': 'COP ',
            },
            order_number="123",
            table_number="5",
            customer_name="John",
            cashier_name="Jane",
            payment_method="Cash",
            amount_paid=20000,
            tax_rate=19,
            discount_percent=10,
            notes="Special order",
        )
        assert result is True

    def test_print_receipt_with_discount_amount(self, connected_printer):
        """Test receipt with fixed discount amount."""
        result = connected_printer.print_receipt(
            header="TEST",
            items=[{"nombre": "Item", "precio": 10000}],
            discount_amount=1000,
        )
        assert result is True

    def test_print_receipt_handles_error(self, connected_printer):
        """Test receipt handles printing errors."""
        connected_printer.printer.text.side_effect = Exception("Error")
        result = connected_printer.print_receipt(
            header="TEST",
            items=[{"nombre": "Item", "precio": 1000}]
        )
        assert result is False


# =============================================================================
# Test: Dos Tintos Receipt
# =============================================================================

class TestDosTintosReceipt:
    """Tests for Dos Tintos specific receipt."""

    def test_print_dostintos_receipt_minimal(self, connected_printer):
        """Test minimal Dos Tintos receipt."""
        result = connected_printer.print_dostintos_receipt(
            items=[{"nombre": "Tinto", "precio": 2000}],
            order_number="42"
        )
        assert result is True

    def test_print_dostintos_receipt_full(self, connected_printer):
        """Test full Dos Tintos receipt."""
        result = connected_printer.print_dostintos_receipt(
            items=[
                {"nombre": "Tinto Especial", "cantidad": 2, "precio": 4000},
                {"nombre": "Cappuccino", "cantidad": 1, "precio": 10000},
                {"nombre": "Croissant", "cantidad": 3, "precio": 4500},
            ],
            order_number="42",
            nit="900123456",
            address="Calle 123 #45-67",
            open_cash_drawer=True,
        )
        assert result is True

    def test_print_dostintos_receipt_formats_prices(self, connected_printer):
        """Test that prices are formatted with dots as thousand separator."""
        connected_printer.print_dostintos_receipt(
            items=[{"nombre": "Item", "precio": 10000}],
            order_number="1"
        )
        # Check that formatted price appears in output
        calls = [str(call) for call in connected_printer.printer.text.call_args_list]
        text_output = ''.join(calls)
        assert '$10.000' in text_output or '10.000' in text_output

    def test_print_dostintos_receipt_without_logo(self, connected_printer):
        """Test receipt prints fallback text when logo not available."""
        with patch('app.services.printer.PIL_AVAILABLE', False):
            result = connected_printer.print_dostintos_receipt(
                items=[{"nombre": "Test", "precio": 1000}],
                order_number="1"
            )
            # Should still succeed with text fallback
            assert result is True


# =============================================================================
# Test: Cash Drawer
# =============================================================================

class TestCashDrawer:
    """Tests for cash drawer control."""

    def test_open_cash_drawer_default(self, connected_printer):
        """Test opening cash drawer with defaults."""
        result = connected_printer.open_cash_drawer()
        assert result is True
        # Check ESC p command was sent
        connected_printer.printer._raw.assert_called()

    def test_open_cash_drawer_pin5(self, connected_printer):
        """Test opening cash drawer on pin 5."""
        result = connected_printer.open_cash_drawer(pin=5)
        assert result is True

    def test_open_cash_drawer_custom_timing(self, connected_printer):
        """Test opening cash drawer with custom timing."""
        result = connected_printer.open_cash_drawer(
            pin=2,
            on_time=50,
            off_time=200
        )
        assert result is True

    def test_open_cash_drawer_auto_connects(self, printer_service, mock_usb_printer):
        """Test cash drawer auto-connects."""
        result = printer_service.open_cash_drawer()
        assert result is True


# =============================================================================
# Test: Barcode Printing
# =============================================================================

class TestBarcodePrinting:
    """Tests for barcode printing."""

    def test_print_barcode_default(self, connected_printer):
        """Test printing barcode with defaults."""
        result = connected_printer.print_barcode("123456789012")
        assert result is True

    def test_print_barcode_ean13(self, connected_printer):
        """Test printing EAN13 barcode."""
        result = connected_printer.print_barcode(
            "123456789012",
            barcode_type="EAN13",
            height=80,
            width=3
        )
        assert result is True

    def test_print_barcode_code39(self, connected_printer):
        """Test printing CODE39 barcode."""
        result = connected_printer.print_barcode(
            "ABC123",
            barcode_type="CODE39"
        )
        assert result is True

    def test_print_barcode_text_positions(self, connected_printer):
        """Test barcode text position options."""
        for position in ['none', 'above', 'below', 'both']:
            result = connected_printer.print_barcode(
                "123456",
                text_position=position
            )
            assert result is True


# =============================================================================
# Test: QR Code Printing
# =============================================================================

class TestQRCodePrinting:
    """Tests for QR code printing."""

    def test_print_qr_code_default(self, connected_printer):
        """Test printing QR code with defaults."""
        result = connected_printer.print_qr_code("https://example.com")
        assert result is True

    def test_print_qr_code_custom_size(self, connected_printer):
        """Test printing QR code with custom size."""
        result = connected_printer.print_qr_code(
            "Test data",
            size=10
        )
        assert result is True

    def test_print_qr_code_error_correction_levels(self, connected_printer):
        """Test QR code error correction levels."""
        for level in ['L', 'M', 'Q', 'H']:
            result = connected_printer.print_qr_code(
                "Test",
                error_correction=level
            )
            assert result is True

    def test_print_qr_code_fallback(self, connected_printer):
        """Test QR code fallback to manual commands."""
        connected_printer.printer.qr.side_effect = Exception("QR not supported")
        result = connected_printer.print_qr_code("Fallback test")
        assert result is True  # Should use fallback


# =============================================================================
# Test: Image Printing
# =============================================================================

class TestImagePrinting:
    """Tests for image printing."""

    def test_print_image_not_available(self, connected_printer):
        """Test image printing when PIL not available."""
        with patch('app.services.printer.PIL_AVAILABLE', False):
            result = connected_printer.print_image("base64data")
            assert result is False

    def test_print_image_invalid_base64(self, connected_printer):
        """Test image printing with invalid base64."""
        result = connected_printer.print_image("invalid_base64!")
        assert result is False


# =============================================================================
# Test: Test Page
# =============================================================================

class TestTestPage:
    """Tests for test page printing."""

    def test_print_test_page(self, connected_printer):
        """Test printing test page."""
        result = connected_printer.print_test_page()
        assert result is True
        connected_printer.printer.cut.assert_called()


# =============================================================================
# Test: USB Device Discovery
# =============================================================================

class TestUSBDeviceDiscovery:
    """Tests for USB device discovery."""

    def test_find_usb_printers_empty(self):
        """Test finding printers when none connected."""
        with patch('app.services.printer.usb.core.find', return_value=[]):
            devices = find_usb_printers()
            assert devices == []

    def test_find_usb_printers_with_devices(self):
        """Test finding printers with devices."""
        mock_device = MagicMock()
        mock_device.idVendor = 0x0416
        mock_device.idProduct = 0x5011
        mock_device.iManufacturer = None
        mock_device.iProduct = None

        with patch('app.services.printer.usb.core.find', return_value=[mock_device]):
            devices = find_usb_printers()
            assert len(devices) == 1
            assert devices[0]['vendor_id'] == '0x416'
            assert devices[0]['product_id'] == '0x5011'

    def test_find_usb_printers_handles_errors(self):
        """Test finding printers handles device errors."""
        mock_device = MagicMock()
        mock_device.idVendor = 0x1234
        mock_device.idProduct = 0x5678
        mock_device.iManufacturer = 1
        mock_device.iProduct = 2

        with patch('app.services.printer.usb.core.find', return_value=[mock_device]):
            with patch('app.services.printer.usb.util.get_string', side_effect=Exception("Error")):
                devices = find_usb_printers()
                assert len(devices) == 1
                assert devices[0]['manufacturer'] == 'Unknown'
