"""
Printer status and configuration endpoints.
"""
from fastapi import APIRouter, HTTPException

from app.api.deps import get_printer_service, reset_printer_service
from app.models.schemas import PrinterConfig
from app.services.printer import find_usb_printers

router = APIRouter()


@router.get("/status")
async def printer_status():
    """Check printer connection status."""
    printer_service = get_printer_service()
    connected = printer_service.connect()

    return {
        "connected": connected,
        "vendor_id": hex(printer_service.vendor_id),
        "product_id": hex(printer_service.product_id)
    }


@router.get("/usb-devices")
async def list_usb_devices():
    """
    List connected USB devices.
    Useful for finding printer vendor_id and product_id.
    """
    try:
        devices = find_usb_printers()
        return {"devices": devices}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/config")
async def configure_printer(config: PrinterConfig):
    """Configure printer USB IDs."""
    try:
        vendor_id = int(config.vendor_id, 16)
        product_id = int(config.product_id, 16)

        printer_service = reset_printer_service(vendor_id, product_id)
        connected = printer_service.connect()

        return {
            "success": True,
            "connected": connected,
            "vendor_id": config.vendor_id,
            "product_id": config.product_id
        }
    except ValueError as e:
        raise HTTPException(status_code=400, detail=f"Invalid IDs: {e}")


@router.post("/reset")
async def reset_printer():
    """Reset printer to default state."""
    printer_service = get_printer_service()
    success = printer_service.reset()

    if not success:
        raise HTTPException(status_code=500, detail="Error resetting printer")

    return {"success": True, "message": "Printer reset successfully"}
