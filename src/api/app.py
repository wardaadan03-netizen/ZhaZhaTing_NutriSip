"""
Complete FastAPI Application for NutriSip
"""
from fastapi import FastAPI, HTTPException, Depends, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from typing import List, Optional
from datetime import datetime
import sys
import os
from pathlib import Path

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent.parent))

from src.api.routes import router
from src.api.middleware import LoggingMiddleware
from src.utils.logger import setup_logger
from src.utils.config import load_config

# Setup logging
setup_logger(log_level="INFO", log_file="logs/api.log")

# Load config
config = load_config()

# Create FastAPI app
app = FastAPI(
    title="NutriSip API",
    description="Global Healthy Beverage & Soup Recommender System",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Add custom middleware
app.add_middleware(LoggingMiddleware)

# Include routers
app.include_router(router, prefix="/api/v1")

# Static files
web_path = Path(__file__).parent.parent.parent / "web_app" / "frontend"
if web_path.exists():
    app.mount("/static", StaticFiles(directory=str(web_path)), name="static")

# ============================================
# HEALTH AND ROOT ENDPOINTS
# ============================================

@app.get("/")
async def root():
    """Root endpoint with API information"""
    return {
        "name": "NutriSip API",
        "version": "1.0.0",
        "description": "Global Healthy Beverage & Soup Recommender",
        "endpoints": {
            "docs": "/docs",
            "health": "/health",
            "recommendations": "/api/v1/recommend",
            "search": "/api/v1/search",
            "web": "/web"
        },
        "status": "online",
        "timestamp": datetime.now().isoformat()
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat()
    }

@app.get("/web")
async def serve_web():
    """Serve the web interface"""
    web_index = Path(__file__).parent.parent.parent / "web_app" / "frontend" / "index.html"
    if web_index.exists():
        return FileResponse(web_index)
    return JSONResponse(
        status_code=404,
        content={"error": "Web interface not found. Please run from project root."}
    )

# ============================================
# MAIN ENTRY POINT
# ============================================

if __name__ == "__main__":
    import uvicorn
    
    # Use localhost for browser access
    host = "127.0.0.1"  # Changed from 0.0.0.0
    port = 8000
    
    print(f"\n{'='*60}")
    print(f"🍜 NutriSip API Server")
    print(f"{'='*60}")
    print(f"API Docs:  http://{host}:{port}/docs")
    print(f"Web:       http://{host}:{port}/web")
    print(f"Health:    http://{host}:{port}/health")
    print(f"{'='*60}\n")
    
    uvicorn.run(app, host=host, port=port)