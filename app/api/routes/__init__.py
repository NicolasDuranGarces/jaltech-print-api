"""
API Routes package.
"""
from fastapi import APIRouter

from app.api.routes import printer, print, cash_drawer

api_router = APIRouter()

# Include all route modules
api_router.include_router(printer.router, prefix="/printer", tags=["Printer"])
api_router.include_router(print.router, prefix="/print", tags=["Print"])
api_router.include_router(cash_drawer.router, prefix="/cash-drawer", tags=["Cash Drawer"])
