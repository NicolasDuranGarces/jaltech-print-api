"""
API Dependencies - shared resources across routes.
"""
from app.config import get_settings
from app.services.printer import PrinterService

# Global printer service instance
_printer_service: PrinterService | None = None


def get_printer_service() -> PrinterService:
    """Get or create printer service instance."""
    global _printer_service

    if _printer_service is None:
        settings = get_settings()
        _printer_service = PrinterService(
            vendor_id=settings.vendor_id_int,
            product_id=settings.product_id_int
        )

    return _printer_service


def reset_printer_service(vendor_id: int, product_id: int) -> PrinterService:
    """Reset printer service with new configuration."""
    global _printer_service

    if _printer_service is not None:
        _printer_service.disconnect()

    _printer_service = PrinterService(
        vendor_id=vendor_id,
        product_id=product_id
    )

    return _printer_service
