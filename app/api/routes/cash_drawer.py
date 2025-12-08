"""
Cash drawer endpoints.
"""
from typing import Optional
from fastapi import APIRouter, HTTPException

from app.api.deps import get_printer_service
from app.models.schemas import OpenCashDrawerRequest

router = APIRouter()


@router.post("/open")
async def open_cash_drawer(request: Optional[OpenCashDrawerRequest] = None):
    """
    Open the cash drawer.

    Options:
    - pin: 2 or 5 (default: 2) - RJ11 connector pin
    - on_time: pulse ON time in ms*2 (default: 25 = 50ms)
    - off_time: pulse OFF time in ms*2 (default: 250 = 500ms)

    Without body: uses default values.
    """
    printer_service = get_printer_service()

    if request:
        success = printer_service.open_cash_drawer(
            pin=request.pin,
            on_time=request.on_time,
            off_time=request.off_time
        )
    else:
        success = printer_service.open_cash_drawer()

    if not success:
        raise HTTPException(status_code=500, detail="Error opening cash drawer")

    return {"success": True, "message": "Cash drawer opened successfully"}
