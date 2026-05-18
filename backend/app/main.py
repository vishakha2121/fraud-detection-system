"""
Main Application Entry Point - Minimal Version
"""

from fastapi import FastAPI
from fastapi.responses import JSONResponse
from datetime import datetime

from . import app
from .config import settings

@app.get("/")
async def root():
    """Root endpoint"""
    return JSONResponse({
        "success": True,
        "message": "Fraud Detection System API is running",
        "data": {
            "version": "1.0.0",
            "status": "active",
            "timestamp": datetime.now().isoformat()
        }
    })

@app.get("/api/health")
async def health_check():
    """Health check endpoint"""
    return JSONResponse({
        "success": True,
        "message": "System healthy",
        "data": {
            "status": "ok",
            "timestamp": datetime.now().isoformat()
        }
    })