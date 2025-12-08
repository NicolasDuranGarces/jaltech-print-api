"""
Enums for printer formatting options.
"""
from enum import Enum


class TextAlign(str, Enum):
    """Text alignment options."""
    LEFT = "left"
    CENTER = "center"
    RIGHT = "right"


class TextSize(str, Enum):
    """Text size options."""
    NORMAL = "normal"
    DOUBLE_HEIGHT = "double_height"
    DOUBLE_WIDTH = "double_width"
    DOUBLE = "double"  # Double width and height


class FontType(str, Enum):
    """Font type options."""
    A = "a"  # Font A (12x24)
    B = "b"  # Font B (9x17)


class BarcodeType(str, Enum):
    """Barcode type options."""
    UPC_A = "UPC-A"
    UPC_E = "UPC-E"
    EAN13 = "EAN13"
    EAN8 = "EAN8"
    CODE39 = "CODE39"
    ITF = "ITF"
    CODABAR = "CODABAR"
    CODE93 = "CODE93"
    CODE128 = "CODE128"


class QRErrorCorrection(str, Enum):
    """QR code error correction levels."""
    L = "L"  # 7% recovery
    M = "M"  # 15% recovery
    Q = "Q"  # 25% recovery
    H = "H"  # 30% recovery
