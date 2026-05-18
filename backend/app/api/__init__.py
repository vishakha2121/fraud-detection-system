"""
API Routes Module for Fraud Detection System
"""

from fastapi import APIRouter
from .routes import transactions, alerts, dashboard, model, explainability
from .websocket import live_alerts

# Create main API router
api_router = APIRouter(prefix="/api")

# Include all route modules
api_router.include_router(transactions.router, prefix="/transactions", tags=["Transactions"])
api_router.include_router(alerts.router, prefix="/alerts", tags=["Alerts"])
api_router.include_router(dashboard.router, prefix="/dashboard", tags=["Dashboard"])
api_router.include_router(model.router, prefix="/model", tags=["Model"])
api_router.include_router(explainability.router, prefix="/explain", tags=["Explainability"])

# Export websocket handler
websocket_handler = live_alerts.websocket_endpoint