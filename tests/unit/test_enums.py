"""
Unit tests for enums module.
"""
from app.models.enums import TextAlign, TextSize, FontType, BarcodeType, QRErrorCorrection


class TestTextAlignEnum:
    """Tests for TextAlign enum."""

    def test_text_align_values(self):
        """Test TextAlign enum values."""
        assert TextAlign.LEFT.value == "left"
        assert TextAlign.CENTER.value == "center"
        assert TextAlign.RIGHT.value == "right"

    def test_text_align_members(self):
        """Test TextAlign has all expected members."""
        members = [e.value for e in TextAlign]
        assert "left" in members
        assert "center" in members
        assert "right" in members


class TestTextSizeEnum:
    """Tests for TextSize enum."""

    def test_text_size_values(self):
        """Test TextSize enum values."""
        assert TextSize.NORMAL.value == "normal"
        assert TextSize.DOUBLE_HEIGHT.value == "double_height"
        assert TextSize.DOUBLE_WIDTH.value == "double_width"
        assert TextSize.DOUBLE.value == "double"


class TestFontTypeEnum:
    """Tests for FontType enum."""

    def test_font_type_values(self):
        """Test FontType enum values."""
        assert FontType.A.value == "a"
        assert FontType.B.value == "b"


class TestBarcodeTypeEnum:
    """Tests for BarcodeType enum."""

    def test_barcode_type_values(self):
        """Test BarcodeType enum values."""
        assert BarcodeType.CODE128.value == "CODE128"
        assert BarcodeType.EAN13.value == "EAN13"
        assert BarcodeType.CODE39.value == "CODE39"
        assert BarcodeType.UPC_A.value == "UPC-A"


class TestQRErrorCorrectionEnum:
    """Tests for QRErrorCorrection enum."""

    def test_qr_error_correction_values(self):
        """Test QRErrorCorrection enum values."""
        assert QRErrorCorrection.L.value == "L"
        assert QRErrorCorrection.M.value == "M"
        assert QRErrorCorrection.Q.value == "Q"
        assert QRErrorCorrection.H.value == "H"

    def test_qr_error_correction_levels(self):
        """Test QR error correction levels exist."""
        levels = [e.value for e in QRErrorCorrection]
        # All 4 error correction levels should exist
        assert len(levels) == 4
        assert all(level in ["L", "M", "Q", "H"] for level in levels)
