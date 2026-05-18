"""
WebSocket Module for Real-time Communication
"""

from .live_alerts import websocket_endpoint, AlertWebSocketManager

__all__ = ["websocket_endpoint", "AlertWebSocketManager"]