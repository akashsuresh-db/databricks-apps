#!/usr/bin/env python3
"""Script to run the FastAPI backend server."""

import uvicorn
from config import settings

if __name__ == "__main__":
    print(f"Starting FastAPI backend on {settings.fastapi_host}:{settings.fastapi_port}")
    print(f"Backend URL: http://{settings.fastapi_host}:{settings.fastapi_port}")
    print(f"API docs available at: http://{settings.fastapi_host}:{settings.fastapi_port}/docs")
    
    uvicorn.run(
        "backend.main:app",
        host=settings.fastapi_host,
        port=settings.fastapi_port,
        reload=settings.fastapi_debug,
        log_level="info"
    )
