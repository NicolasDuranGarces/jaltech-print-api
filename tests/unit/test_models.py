"""
Unit tests for Pydantic models.
"""
import pytest
from pydantic import ValidationError

from app.models.schemas import (
    TextStyle,
    PrintTextRequest,
    ReceiptItem,
    ReceiptStyle,
    PrintReceiptRequest,
    DosTintosReceiptItem,
    DosTintosReceiptRequest,
    PrinterConfig,
    PrintBarcodeRequest,
    PrintQRCodeRequest,
    PrintImageRequest,
    PrintLineRequest,
    OpenCashDrawerRequest,
)
from app.models.enums import TextAlign, TextSize, FontType, BarcodeType, QRErrorCorrection


# =============================================================================
# Test: Enums
# =============================================================================

class TestEnums:
    """Tests for enum values."""

    def test_text_align_values(self):
        """Test TextAlign enum values."""
        assert TextAlign.LEFT.value == "left"
        assert TextAlign.CENTER.value == "center"
        assert TextAlign.RIGHT.value == "right"

    def test_text_size_values(self):
        """Test TextSize enum values."""
        assert TextSize.NORMAL.value == "normal"
        assert TextSize.DOUBLE_HEIGHT.value == "double_height"
        assert TextSize.DOUBLE_WIDTH.value == "double_width"
        assert TextSize.DOUBLE.value == "double"

    def test_font_type_values(self):
        """Test FontType enum values."""
        assert FontType.A.value == "a"
        assert FontType.B.value == "b"

    def test_barcode_type_values(self):
        """Test BarcodeType enum values."""
        assert BarcodeType.CODE128.value == "CODE128"
        assert BarcodeType.EAN13.value == "EAN13"
        assert BarcodeType.QR_ERROR_CORRECTION_values = ["L", "M", "Q", "H"]

    def test_qr_error_correction_values(self):
        """Test QRErrorCorrection enum values."""
        assert QRErrorCorrection.L.value == "L"
        assert QRErrorCorrection.M.value == "M"
        assert QRErrorCorrection.Q.value == "Q"
        assert QRErrorCorrection.H.value == "H"


# =============================================================================
# Test: TextStyle
# =============================================================================

class TestTextStyle:
    """Tests for TextStyle model."""

    def test_default_values(self):
        """Test default values."""
        style = TextStyle()
        assert style.bold is False
        assert style.underline is False
        assert style.align == TextAlign.LEFT
        assert style.size == TextSize.NORMAL
        assert style.font == FontType.A
        assert style.inverted is False

    def test_custom_values(self):
        """Test custom values."""
        style = TextStyle(
            bold=True,
            underline=True,
            align=TextAlign.CENTER,
            size=TextSize.DOUBLE,
            inverted=True
        )
        assert style.bold is True
        assert style.align == TextAlign.CENTER


# =============================================================================
# Test: PrintTextRequest
# =============================================================================

class TestPrintTextRequest:
    """Tests for PrintTextRequest model."""

    def test_minimal_request(self):
        """Test minimal request."""
        request = PrintTextRequest(text="Hello")
        assert request.text == "Hello"
        assert request.cut is True
        assert request.style is None

    def test_with_style(self):
        """Test request with style."""
        request = PrintTextRequest(
            text="Bold text",
            style=TextStyle(bold=True)
        )
        assert request.style.bold is True

    def test_feed_validation(self):
        """Test feed line validation."""
        # Valid
        request = PrintTextRequest(text="Test", feed_before=5, feed_after=10)
        assert request.feed_before == 5

        # Invalid - too many
        with pytest.raises(ValidationError):
            PrintTextRequest(text="Test", feed_before=15)

    def test_empty_text_allowed(self):
        """Test empty text is allowed."""
        request = PrintTextRequest(text="")
        assert request.text == ""


# =============================================================================
# Test: ReceiptItem
# =============================================================================

class TestReceiptItem:
    """Tests for ReceiptItem model."""

    def test_minimal_item(self):
        """Test minimal item."""
        item = ReceiptItem(nombre="Product", precio=1000)
        assert item.nombre == "Product"
        assert item.precio == 1000
        assert item.cantidad == 1
        assert item.total is None

    def test_with_quantity(self):
        """Test item with quantity."""
        item = ReceiptItem(nombre="Product", cantidad=5, precio=1000)
        assert item.cantidad == 5

    def test_with_custom_total(self):
        """Test item with custom total."""
        item = ReceiptItem(nombre="Product", cantidad=2, precio=1000, total=1800)
        assert item.total == 1800

    def test_with_bold(self):
        """Test item with bold."""
        item = ReceiptItem(nombre="Special", precio=5000, bold=True)
        assert item.bold is True


# =============================================================================
# Test: ReceiptStyle
# =============================================================================

class TestReceiptStyle:
    """Tests for ReceiptStyle model."""

    def test_default_values(self):
        """Test default values."""
        style = ReceiptStyle()
        assert style.header_align == TextAlign.CENTER
        assert style.header_bold is True
        assert style.separator_char == "-"
        assert style.separator_width == 32
        assert style.currency_symbol == "$"

    def test_custom_currency(self):
        """Test custom currency symbol."""
        style = ReceiptStyle(currency_symbol="COP ")
        assert style.currency_symbol == "COP "

    def test_separator_validation(self):
        """Test separator validation."""
        # Valid
        style = ReceiptStyle(separator_char="=", separator_width=40)
        assert style.separator_char == "="

        # Invalid - char too long
        with pytest.raises(ValidationError):
            ReceiptStyle(separator_char="--")

        # Invalid - width out of range
        with pytest.raises(ValidationError):
            ReceiptStyle(separator_width=100)


# =============================================================================
# Test: PrintReceiptRequest
# =============================================================================

class TestPrintReceiptRequest:
    """Tests for PrintReceiptRequest model."""

    def test_minimal_request(self):
        """Test minimal request."""
        request = PrintReceiptRequest(
            items=[ReceiptItem(nombre="Item", precio=1000)]
        )
        assert request.header == "RECIBO"
        assert len(request.items) == 1

    def test_full_request(self):
        """Test full request with all options."""
        request = PrintReceiptRequest(
            header="MY STORE",
            subheader="Best prices",
            items=[
                ReceiptItem(nombre="A", precio=1000),
                ReceiptItem(nombre="B", precio=2000),
            ],
            footer="Thanks!",
            order_number="123",
            table_number="5",
            customer_name="John",
            cashier_name="Jane",
            payment_method="Cash",
            amount_paid=5000,
            tax_rate=19,
            discount_percent=10,
        )
        assert request.order_number == "123"
        assert request.tax_rate == 19

    def test_tax_rate_validation(self):
        """Test tax rate validation."""
        # Valid
        request = PrintReceiptRequest(
            items=[ReceiptItem(nombre="Item", precio=1000)],
            tax_rate=19
        )
        assert request.tax_rate == 19

        # Invalid - over 100
        with pytest.raises(ValidationError):
            PrintReceiptRequest(
                items=[ReceiptItem(nombre="Item", precio=1000)],
                tax_rate=150
            )


# =============================================================================
# Test: DosTintosReceiptRequest
# =============================================================================

class TestDosTintosReceiptRequest:
    """Tests for DosTintosReceiptRequest model."""

    def test_minimal_request(self):
        """Test minimal request."""
        request = DosTintosReceiptRequest(
            items=[DosTintosReceiptItem(nombre="Tinto", precio=2000)],
            order_number="42"
        )
        assert request.order_number == "42"
        assert request.nit is None  # Uses default from config
        assert request.address is None

    def test_with_custom_nit(self):
        """Test with custom NIT."""
        request = DosTintosReceiptRequest(
            items=[DosTintosReceiptItem(nombre="Tinto", precio=2000)],
            order_number="42",
            nit="900123456"
        )
        assert request.nit == "900123456"

    def test_order_number_required(self):
        """Test order_number is required."""
        with pytest.raises(ValidationError):
            DosTintosReceiptRequest(
                items=[DosTintosReceiptItem(nombre="Tinto", precio=2000)]
            )


# =============================================================================
# Test: PrinterConfig
# =============================================================================

class TestPrinterConfig:
    """Tests for PrinterConfig model."""

    def test_valid_config(self):
        """Test valid configuration."""
        config = PrinterConfig(vendor_id="0x0416", product_id="0x5011")
        assert config.vendor_id == "0x0416"
        assert config.product_id == "0x5011"

    def test_with_endpoints(self):
        """Test with custom endpoints."""
        config = PrinterConfig(
            vendor_id="0x0416",
            product_id="0x5011",
            in_ep="0x81",
            out_ep="0x03"
        )
        assert config.in_ep == "0x81"


# =============================================================================
# Test: PrintBarcodeRequest
# =============================================================================

class TestPrintBarcodeRequest:
    """Tests for PrintBarcodeRequest model."""

    def test_minimal_request(self):
        """Test minimal request."""
        request = PrintBarcodeRequest(data="123456789012")
        assert request.data == "123456789012"
        assert request.barcode_type == BarcodeType.CODE128
        assert request.height == 64

    def test_custom_request(self):
        """Test custom request."""
        request = PrintBarcodeRequest(
            data="123456789012",
            barcode_type=BarcodeType.EAN13,
            height=100,
            width=4,
            text_position="above"
        )
        assert request.barcode_type == BarcodeType.EAN13
        assert request.height == 100

    def test_height_validation(self):
        """Test height validation."""
        with pytest.raises(ValidationError):
            PrintBarcodeRequest(data="123", height=300)


# =============================================================================
# Test: PrintQRCodeRequest
# =============================================================================

class TestPrintQRCodeRequest:
    """Tests for PrintQRCodeRequest model."""

    def test_minimal_request(self):
        """Test minimal request."""
        request = PrintQRCodeRequest(data="https://example.com")
        assert request.data == "https://example.com"
        assert request.size == 6
        assert request.error_correction == QRErrorCorrection.M

    def test_size_validation(self):
        """Test size validation."""
        # Valid
        request = PrintQRCodeRequest(data="test", size=10)
        assert request.size == 10

        # Invalid
        with pytest.raises(ValidationError):
            PrintQRCodeRequest(data="test", size=20)


# =============================================================================
# Test: PrintLineRequest
# =============================================================================

class TestPrintLineRequest:
    """Tests for PrintLineRequest model."""

    def test_default_values(self):
        """Test default values."""
        request = PrintLineRequest()
        assert request.char == "-"
        assert request.width == 32
        assert request.bold is False

    def test_custom_values(self):
        """Test custom values."""
        request = PrintLineRequest(char="=", width=40, bold=True)
        assert request.char == "="
        assert request.width == 40


# =============================================================================
# Test: OpenCashDrawerRequest
# =============================================================================

class TestOpenCashDrawerRequest:
    """Tests for OpenCashDrawerRequest model."""

    def test_default_values(self):
        """Test default values."""
        request = OpenCashDrawerRequest()
        assert request.pin == 2
        assert request.on_time == 25
        assert request.off_time == 250

    def test_pin_validation(self):
        """Test pin validation (only 2 or 5 allowed)."""
        request = OpenCashDrawerRequest(pin=5)
        assert request.pin == 5

        with pytest.raises(ValidationError):
            OpenCashDrawerRequest(pin=3)

    def test_timing_validation(self):
        """Test timing validation."""
        # Valid
        request = OpenCashDrawerRequest(on_time=50, off_time=200)
        assert request.on_time == 50

        # Invalid
        with pytest.raises(ValidationError):
            OpenCashDrawerRequest(on_time=300)
