#!/usr/bin/env python3
"""Script to run the Dash frontend server."""

from frontend.app import app
from config import settings

if __name__ == "__main__":
    print(f"Starting Dash frontend on {settings.dash_host}:{settings.dash_port}")
    print(f"Frontend URL: http://{settings.dash_host}:{settings.dash_port}")
    print("Make sure the FastAPI backend is running before using the chat functionality.")
    
    app.run_server(
        host=settings.dash_host,
        port=settings.dash_port,
        debug=settings.dash_debug
    )
