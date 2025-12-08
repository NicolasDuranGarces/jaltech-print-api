"""
Pydantic schemas for API requests.
"""
from pydantic import BaseModel, Field
from typing import Optional, Literal

from app.models.enums import TextAlign, TextSize, FontType, BarcodeType, QRErrorCorrection


# =============================================================================
# Text Printing
# =============================================================================

class TextStyle(BaseModel):
    """Text style options."""
    bold: bool = False
    underline: bool = False
    double_strike: bool = False
    align: TextAlign = TextAlign.LEFT
    size: TextSize = TextSize.NORMAL
    font: FontType = FontType.A
    inverted: bool = False  # White text on black background


class PrintTextRequest(BaseModel):
    """Request for printing text with formatting options."""
    text: str
    cut: bool = True
    style: Optional[TextStyle] = None
    feed_before: int = Field(default=0, ge=0, le=10, description="Blank lines before text")
    feed_after: int = Field(default=0, ge=0, le=10, description="Blank lines after text")


# =============================================================================
# Receipt Printing
# =============================================================================

class ReceiptItem(BaseModel):
    """Individual item in a receipt."""
    nombre: str
    cantidad: int = 1
    precio: float
    total: Optional[float] = None
    bold: bool = False
    show_unit_price: bool = True


class ReceiptStyle(BaseModel):
    """Global styles for receipt."""
    header_align: TextAlign = TextAlign.CENTER
    header_bold: bool = True
    header_size: TextSize = TextSize.NORMAL
    items_align: TextAlign = TextAlign.LEFT
    footer_align: TextAlign = TextAlign.CENTER
    footer_bold: bool = False
    total_bold: bool = True
    total_size: TextSize = TextSize.NORMAL
    separator_char: str = Field(default="-", max_length=1)
    separator_width: int = Field(default=32, ge=20, le=48)
    currency_symbol: str = Field(default="$", max_length=5)
    show_item_number: bool = False
    show_subtotal: bool = False
    show_date: bool = False
    show_time: bool = False
    date_format: str = Field(default="%d/%m/%Y", max_length=20)
    time_format: str = Field(default="%H:%M:%S", max_length=20)


class PrintReceiptRequest(BaseModel):
    """Request for printing a full receipt."""
    header: str = "RECIBO"
    subheader: Optional[str] = None
    items: list[ReceiptItem]
    footer: str = "Gracias por su compra!"
    cut: bool = True
    open_cash_drawer: Optional[bool] = None
    style: Optional[ReceiptStyle] = None
    # Additional optional fields
    order_number: Optional[str] = None
    table_number: Optional[str] = None
    customer_name: Optional[str] = None
    cashier_name: Optional[str] = None
    payment_method: Optional[str] = None
    amount_paid: Optional[float] = None
    change_due: Optional[float] = None
    tax_rate: Optional[float] = Field(default=None, ge=0, le=100)
    discount_percent: Optional[float] = Field(default=None, ge=0, le=100)
    discount_amount: Optional[float] = None
    notes: Optional[str] = None
    barcode: Optional[str] = None
    qr_code: Optional[str] = None


# =============================================================================
# Dos Tintos Receipt
# =============================================================================

class DosTintosReceiptItem(BaseModel):
    """Item for Dos Tintos receipt."""
    nombre: str
    cantidad: int = 1
    precio: float
    total: Optional[float] = None


class DosTintosReceiptRequest(BaseModel):
    """Request for Dos Tintos style receipt."""
    items: list[DosTintosReceiptItem]
    order_number: str
    nit: Optional[str] = None  # Uses default from config if not provided
    address: Optional[str] = None  # Uses default from config if not provided
    cut: bool = True
    open_cash_drawer: Optional[bool] = None


# =============================================================================
# Printer Configuration
# =============================================================================

class PrinterConfig(BaseModel):
    """Printer configuration."""
    vendor_id: str  # Hex format: "0x0416"
    product_id: str  # Hex format: "0x5011"
    in_ep: Optional[str] = None  # Input endpoint: "0x81"
    out_ep: Optional[str] = None  # Output endpoint: "0x03"


# =============================================================================
# Barcode & QR
# =============================================================================

class PrintBarcodeRequest(BaseModel):
    """Request for printing barcode."""
    data: str
    barcode_type: BarcodeType = BarcodeType.CODE128
    height: int = Field(default=64, ge=1, le=255)
    width: int = Field(default=3, ge=1, le=6)
    text_position: Literal["none", "above", "below", "both"] = "below"
    align: TextAlign = TextAlign.CENTER
    cut: bool = True


class PrintQRCodeRequest(BaseModel):
    """Request for printing QR code."""
    data: str
    size: int = Field(default=6, ge=1, le=16, description="Module size (1-16)")
    error_correction: QRErrorCorrection = QRErrorCorrection.M
    align: TextAlign = TextAlign.CENTER
    cut: bool = True


# =============================================================================
# Image & Line
# =============================================================================

class PrintImageRequest(BaseModel):
    """Request for printing image from base64."""
    image_base64: str
    align: TextAlign = TextAlign.CENTER
    high_density: bool = True
    cut: bool = True


class PrintLineRequest(BaseModel):
    """Request for printing decorative line."""
    char: str = Field(default="-", max_length=1)
    width: int = Field(default=32, ge=1, le=48)
    bold: bool = False
    cut: bool = False


# =============================================================================
# Cash Drawer
# =============================================================================

class OpenCashDrawerRequest(BaseModel):
    """Request for opening cash drawer."""
    pin: Literal[2, 5] = 2  # Pin 2 or 5
    on_time: int = Field(default=25, ge=1, le=255, description="Pulse ON time (ms * 2)")
    off_time: int = Field(default=250, ge=1, le=255, description="Pulse OFF time (ms * 2)")
