#!/usr/bin/env python3
"""
Combined application entry point for Databricks Apps.
Serves both the Dash frontend and FastAPI backend from a single process on port 8080.
"""

import uvicorn
from fastapi import FastAPI
from fastapi.middleware.wsgi import WSGIMiddleware
from config import settings

# Import the backend app first
from backend.main import app as backend_app

# Import and configure the Dash app
from frontend.app import app as dash_app

# The backend already has routes defined under /api/v1/*, /health, /docs
# Now we mount the Dash app at "/" - FastAPI will check its routes first
# before passing requests to the mounted WSGI app
print("🔧 Mounting Dash frontend at root path...")
backend_app.mount("/", WSGIMiddleware(dash_app.server))

# Export the combined app
app = backend_app

if __name__ == "__main__":
    print("=" * 70)
    print("🚀 Starting Databricks Genie Chatbot (Combined Server)")
    print("=" * 70)
    print(f"📡 Server: 0.0.0.0:8080")
    print(f"🎨 Frontend: http://0.0.0.0:8080/")
    print(f"⚡ API: http://0.0.0.0:8080{settings.api_v1_prefix}/")
    print(f"📚 API Docs: http://0.0.0.0:8080/docs")
    print(f"❤️  Health: http://0.0.0.0:8080/health")
    print("=" * 70)
    
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8080,
        log_level="info"
    )

