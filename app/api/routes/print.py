"""
Print endpoints for text, receipts, barcodes, QR codes, and images.
"""
from fastapi import APIRouter, HTTPException

from app.api.deps import get_printer_service
from app.config import get_settings
from app.models.schemas import (
    PrintTextRequest,
    PrintReceiptRequest,
    DosTintosReceiptRequest,
    PrintBarcodeRequest,
    PrintQRCodeRequest,
    PrintImageRequest,
    PrintLineRequest,
)

router = APIRouter()


# =============================================================================
# Text Printing
# =============================================================================

@router.post("/text")
async def print_text(request: PrintTextRequest):
    """
    Print text with formatting options.

    Style options:
    - bold: bold text
    - underline: underlined text
    - double_strike: double strike
    - align: left, center, right
    - size: normal, double_height, double_width, double
    - font: a (12x24), b (9x17)
    - inverted: white text on black background
    """
    printer_service = get_printer_service()
    style = request.style.model_dump() if request.style else None

    success = printer_service.print_text(
        text=request.text,
        cut=request.cut,
        style=style,
        feed_before=request.feed_before,
        feed_after=request.feed_after
    )

    if not success:
        raise HTTPException(status_code=500, detail="Error printing")

    return {"success": True, "message": "Text printed successfully"}


@router.post("/line")
async def print_line(request: PrintLineRequest):
    """Print decorative/separator line."""
    printer_service = get_printer_service()

    success = printer_service.print_line(
        char=request.char,
        width=request.width,
        bold=request.bold,
        cut=request.cut
    )

    if not success:
        raise HTTPException(status_code=500, detail="Error printing line")

    return {"success": True, "message": "Line printed successfully"}


@router.post("/feed")
async def feed_paper(lines: int = 3):
    """Feed paper (1-50 lines)."""
    if lines < 0 or lines > 50:
        raise HTTPException(status_code=400, detail="lines must be between 0 and 50")

    printer_service = get_printer_service()
    success = printer_service.feed_paper(lines)

    if not success:
        raise HTTPException(status_code=500, detail="Error feeding paper")

    return {"success": True, "message": f"Paper fed {lines} lines"}


# =============================================================================
# Receipt Printing
# =============================================================================

@router.post("/receipt")
async def print_receipt(request: PrintReceiptRequest):
    """
    Print a full receipt with customization options.

    See API docs at /docs for full list of options.
    """
    settings = get_settings()
    printer_service = get_printer_service()

    items = [item.model_dump() for item in request.items]
    style = request.style.model_dump() if request.style else None

    success = printer_service.print_receipt(
        header=request.header,
        subheader=request.subheader,
        items=items,
        footer=request.footer,
        cut=request.cut,
        style=style,
        order_number=request.order_number,
        table_number=request.table_number,
        customer_name=request.customer_name,
        cashier_name=request.cashier_name,
        payment_method=request.payment_method,
        amount_paid=request.amount_paid,
        change_due=request.change_due,
        tax_rate=request.tax_rate,
        discount_percent=request.discount_percent,
        discount_amount=request.discount_amount,
        notes=request.notes,
        barcode=request.barcode,
        qr_code=request.qr_code
    )

    if not success:
        raise HTTPException(status_code=500, detail="Error printing receipt")

    # Auto open cash drawer if configured
    should_open = request.open_cash_drawer if request.open_cash_drawer is not None else settings.auto_open_cash_drawer
    cash_drawer_opened = False

    if should_open:
        cash_drawer_opened = printer_service.open_cash_drawer()

    return {
        "success": True,
        "message": "Receipt printed successfully",
        "cash_drawer_opened": cash_drawer_opened
    }


@router.post("/dostintos")
async def print_dostintos_receipt(request: DosTintosReceiptRequest):
    """
    Print Dos Tintos style receipt.

    Format:
    - Logo at top
    - Address and NIT centered
    - Date and time (12h format with AM/PM)
    - Order number
    - Items with format: QTY NAME ... $PRICE
    - Total

    Example:
    ```json
    {
        "items": [
            {"nombre": "Tinto Especial", "cantidad": 2, "precio": 4000},
            {"nombre": "Cappuccino", "cantidad": 1, "precio": 10000},
            {"nombre": "Croissant", "cantidad": 1, "precio": 4500}
        ],
        "order_number": "42",
        "open_cash_drawer": true
    }
    ```
    """
    settings = get_settings()
    printer_service = get_printer_service()

    items = [item.model_dump() for item in request.items]

    success = printer_service.print_dostintos_receipt(
        items=items,
        order_number=request.order_number,
        nit=request.nit or settings.store_nit,
        address=request.address or settings.store_address,
        logo_path=settings.logo_path,
        cut=request.cut,
        open_cash_drawer=request.open_cash_drawer if request.open_cash_drawer is not None else settings.auto_open_cash_drawer
    )

    if not success:
        raise HTTPException(status_code=500, detail="Error printing receipt")

    return {"success": True, "message": "Dos Tintos receipt printed successfully"}


# =============================================================================
# Barcode & QR Code
# =============================================================================

@router.post("/barcode")
async def print_barcode(request: PrintBarcodeRequest):
    """
    Print barcode.

    Supported types:
    - UPC-A, UPC-E, EAN13, EAN8
    - CODE39, ITF, CODABAR
    - CODE93, CODE128
    """
    printer_service = get_printer_service()

    success = printer_service.print_barcode(
        data=request.data,
        barcode_type=request.barcode_type.value,
        height=request.height,
        width=request.width,
        text_position=request.text_position,
        align=request.align.value,
        cut=request.cut
    )

    if not success:
        raise HTTPException(status_code=500, detail="Error printing barcode")

    return {"success": True, "message": "Barcode printed successfully"}


@router.post("/qr")
async def print_qr_code(request: PrintQRCodeRequest):
    """
    Print QR code.

    Error correction levels:
    - L: 7% recovery
    - M: 15% recovery (default)
    - Q: 25% recovery
    - H: 30% recovery
    """
    printer_service = get_printer_service()

    success = printer_service.print_qr_code(
        data=request.data,
        size=request.size,
        error_correction=request.error_correction.value,
        align=request.align.value,
        cut=request.cut
    )

    if not success:
        raise HTTPException(status_code=500, detail="Error printing QR code")

    return {"success": True, "message": "QR code printed successfully"}


# =============================================================================
# Image
# =============================================================================

@router.post("/image")
async def print_image(request: PrintImageRequest):
    """
    Print image from base64.

    The image must be base64 encoded (PNG, JPG, BMP).
    It will be automatically resized to paper width (384px for 58mm).
    """
    printer_service = get_printer_service()

    success = printer_service.print_image(
        image_base64=request.image_base64,
        align=request.align.value,
        high_density=request.high_density,
        cut=request.cut
    )

    if not success:
        raise HTTPException(status_code=500, detail="Error printing image")

    return {"success": True, "message": "Image printed successfully"}


# =============================================================================
# Test Page
# =============================================================================

@router.post("/test")
async def print_test_page():
    """
    Print test page with all features.
    Useful for verifying printer functionality.
    """
    printer_service = get_printer_service()
    success = printer_service.print_test_page()

    if not success:
        raise HTTPException(status_code=500, detail="Error printing test page")

    return {"success": True, "message": "Test page printed successfully"}
