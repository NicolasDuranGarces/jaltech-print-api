"""
Dos Tintos Printer API

REST API for controlling thermal printer and cash drawer.
Run with: uvicorn app.main:app --host 0.0.0.0 --port 8000
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_settings
from app.api.routes import api_router

settings = get_settings()

app = FastAPI(
    title="Dos Tintos - Printer API",
    description="API para controlar impresora termica y caja registradora",
    version="2.0.0"
)

# CORS middleware for tablet/frontend access
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify allowed origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routes
app.include_router(api_router)


@app.get("/")
async def root():
    """Welcome endpoint with API documentation links."""
    return {
        "message": "Dos Tintos - Printer API",
        "version": "2.0.0",
        "docs": "/docs",
        "endpoints": {
            "info": [
                "GET /health - Service health check",
                "GET /printer/status - Printer status",
                "GET /printer/usb-devices - List USB devices",
                "POST /printer/config - Configure printer",
                "POST /printer/reset - Reset printer"
            ],
            "print": [
                "POST /print/dostintos - Print Dos Tintos receipt",
                "POST /print/text - Print styled text",
                "POST /print/receipt - Print full receipt",
                "POST /print/barcode - Print barcode",
                "POST /print/qr - Print QR code",
                "POST /print/image - Print image",
                "POST /print/line - Print decorative line",
                "POST /print/feed - Feed paper",
                "POST /print/test - Print test page"
            ],
            "cash_drawer": [
                "POST /cash-drawer/open - Open cash drawer"
            ]
        }
    }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "ok"}


def start():
    """Entry point for running the server."""
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host=settings.api_host,
        port=settings.api_port,
        reload=True
    )


if __name__ == "__main__":
    start()
