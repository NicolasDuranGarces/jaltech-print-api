#!/bin/bash
# Script to start the printer server

cd "$(dirname "$0")"

# Activate virtual environment if exists
if [ -d "venv" ]; then
    source venv/bin/activate
fi

# Run the server
uvicorn app.main:app --host 0.0.0.0 --port 8000
