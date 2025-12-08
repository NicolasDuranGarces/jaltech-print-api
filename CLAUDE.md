# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

REST API for controlling a JALTECH POS 58mm thermal printer and cash drawer via USB, designed to run on a Raspberry Pi. Built with FastAPI and python-escpos. Primary use case is for Dos Tintos coffee shop receipts.

## Common Commands

```bash
# Start the server
./start.sh
# Or directly:
uvicorn app.main:app --host 0.0.0.0 --port 8000

# Run tests
pytest tests/test_api.py -v

# Find USB printer IDs
python find_printer.py

# Install dependencies
pip install -r requirements.txt
```

## Project Structure

```
printer/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI app entry point
│   ├── config.py            # Settings from environment variables
│   ├── api/
│   │   ├── __init__.py
│   │   ├── deps.py          # Dependencies (printer service instance)
│   │   └── routes/
│   │       ├── __init__.py  # Router aggregation
│   │       ├── printer.py   # Printer status/config endpoints
│   │       ├── print.py     # Print endpoints (text, receipt, etc.)
│   │       └── cash_drawer.py
│   ├── models/
│   │   ├── __init__.py
│   │   ├── enums.py         # TextAlign, TextSize, BarcodeType, etc.
│   │   └── schemas.py       # Pydantic request models
│   └── services/
│       ├── __init__.py
│       └── printer.py       # PrinterService class
├── sources/
│   └── logo.jpeg            # Dos Tintos logo for receipts
├── tests/
│   └── test_api.py
├── .env                     # Environment configuration
├── requirements.txt
├── start.sh
└── find_printer.py          # USB device discovery utility
```

## Architecture

- **app/config.py**: Centralized configuration using pydantic-settings. Loads from `.env` file.

- **app/models/**: Pydantic models split into enums (formatting options) and schemas (API request bodies).

- **app/services/printer.py**: PrinterService class wrapping python-escpos. Handles ESC/POS commands for text, barcodes, QR codes, images, and cash drawer.

- **app/api/routes/**: FastAPI routers organized by domain (printer, print, cash_drawer).

- **app/api/deps.py**: Dependency injection for printer service singleton.

## Key Configuration (.env)

```
PRINTER_VENDOR_ID=0x0416
PRINTER_PRODUCT_ID=0x5011
API_HOST=0.0.0.0
API_PORT=8000
AUTO_OPEN_CASH_DRAWER=true
```

## Main Endpoint

`POST /print/dostintos` - Primary endpoint for Dos Tintos receipts with logo, formatted items (QTY NAME ... $PRICE), and Colombian peso formatting.
