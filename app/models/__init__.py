"""
Pydantic models and enums for the Printer API.
"""
from app.models.enums import TextAlign, TextSize, FontType, BarcodeType, QRErrorCorrection
from app.models.schemas import (
    TextStyle,
    PrintTextRequest,
    ReceiptItem,
    ReceiptStyle,
    PrintReceiptRequest,
    PrinterConfig,
    PrintBarcodeRequest,
    PrintQRCodeRequest,
    PrintImageRequest,
    PrintLineRequest,
    OpenCashDrawerRequest,
    DosTintosReceiptItem,
    DosTintosReceiptRequest,
)

__all__ = [
    # Enums
    "TextAlign",
    "TextSize",
    "FontType",
    "BarcodeType",
    "QRErrorCorrection",
    # Schemas
    "TextStyle",
    "PrintTextRequest",
    "ReceiptItem",
    "ReceiptStyle",
    "PrintReceiptRequest",
    "PrinterConfig",
    "PrintBarcodeRequest",
    "PrintQRCodeRequest",
    "PrintImageRequest",
    "PrintLineRequest",
    "OpenCashDrawerRequest",
    "DosTintosReceiptItem",
    "DosTintosReceiptRequest",
]
