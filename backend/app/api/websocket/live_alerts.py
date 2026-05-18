"""
WebSocket Handler for Live Alerts
"""

from fastapi import WebSocket, WebSocketDisconnect, Depends
from typing import List, Dict, Any
import json
import asyncio
from datetime import datetime
from collections import deque

from ...utils.logger import setup_logger
from ...dependencies import get_redis
from ...services.alert_service import AlertService

logger = setup_logger(__name__)

class AlertWebSocketManager:
    """
    Manages WebSocket connections for real-time alerts
    """
    
    def __init__(self):
        self.active_connections: List[WebSocket] = []
        self.connection_data: Dict[WebSocket, Dict] = {}
        self.alert_history: deque = deque(maxlen=1000)  # Store last 1000 alerts
        
    async def connect(self, websocket: WebSocket, client_info: Dict = None):
        """
        Accept and store new WebSocket connection
        """
        await websocket.accept()
        self.active_connections.append(websocket)
        self.connection_data[websocket] = {
            "connected_at": datetime.now(),
            "client_info": client_info or {},
            "last_heartbeat": datetime.now()
        }
        logger.info(f"WebSocket connected. Total connections: {len(self.active_connections)}")
        
    def disconnect(self, websocket: WebSocket):
        """
        Remove disconnected WebSocket
        """
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)
        if websocket in self.connection_data:
            del self.connection_data[websocket]
        logger.info(f"WebSocket disconnected. Total connections: {len(self.active_connections)}")
    
    async def send_alert(self, alert_data: Dict[str, Any]):
        """
        Send alert to all connected clients
        """
        # Add timestamp if not present
        if "timestamp" not in alert_data:
            alert_data["timestamp"] = datetime.now().isoformat()
        
        # Store in history
        self.alert_history.append(alert_data)
        
        # Send to all active connections
        disconnected = []
        for connection in self.active_connections:
            try:
                await connection.send_json({
                    "type": "alert",
                    "data": alert_data
                })
            except Exception as e:
                logger.error(f"Error sending to websocket: {e}")
                disconnected.append(connection)
        
        # Clean up disconnected clients
        for connection in disconnected:
            self.disconnect(connection)
    
    async def send_batch_alerts(self, alerts: List[Dict[str, Any]]):
        """
        Send multiple alerts at once
        """
        for alert in alerts:
            await self.send_alert(alert)
    
    async def broadcast_stats(self, stats: Dict[str, Any]):
        """
        Broadcast real-time statistics to all clients
        """
        disconnected = []
        for connection in self.active_connections:
            try:
                await connection.send_json({
                    "type": "stats",
                    "data": stats,
                    "timestamp": datetime.now().isoformat()
                })
            except Exception as e:
                logger.error(f"Error broadcasting stats: {e}")
                disconnected.append(connection)
        
        for connection in disconnected:
            self.disconnect(connection)
    
    async def heartbeat_check(self):
        """
        Periodically check client heartbeats
        """
        while True:
            await asyncio.sleep(30)  # Check every 30 seconds
            now = datetime.now()
            disconnected = []
            
            for connection, data in self.connection_data.items():
                last_heartbeat = data.get("last_heartbeat")
                if last_heartbeat and (now - last_heartbeat).seconds > 60:
                    logger.warning(f"Client heartbeat timeout, disconnecting")
                    disconnected.append(connection)
            
            for connection in disconnected:
                try:
                    await connection.close()
                except:
                    pass
                self.disconnect(connection)
    
    def get_connection_stats(self) -> Dict[str, Any]:
        """
        Get statistics about current connections
        """
        return {
            "total_connections": len(self.active_connections),
            "connections_detail": [
                {
                    "connected_at": data["connected_at"].isoformat(),
                    "client_info": data["client_info"]
                }
                for data in self.connection_data.values()
            ],
            "alert_history_count": len(self.alert_history)
        }

# Global instance
alert_manager = AlertWebSocketManager()

# Background task for heartbeat
heartbeat_task = None

async def start_heartbeat():
    """
    Start heartbeat checking background task
    """
    global heartbeat_task
    if heartbeat_task is None:
        heartbeat_task = asyncio.create_task(alert_manager.heartbeat_check())

async def websocket_endpoint(websocket: WebSocket):
    """
    WebSocket endpoint for live alerts
    """
    # Get client info from query parameters
    client_info = {
        "headers": dict(websocket.headers),
        "client": str(websocket.client)
    }
    
    await alert_manager.connect(websocket, client_info)
    
    try:
        # Send initial connection confirmation
        await websocket.send_json({
            "type": "connection",
            "data": {
                "status": "connected",
                "message": "Connected to fraud detection alerts",
                "timestamp": datetime.now().isoformat()
            }
        })
        
        # Handle incoming messages
        while True:
            try:
                data = await websocket.receive_text()
                
                # Parse message
                try:
                    message = json.loads(data)
                except:
                    message = {"type": "text", "data": data}
                
                # Handle different message types
                if message.get("type") == "heartbeat":
                    # Update last heartbeat
                    if websocket in alert_manager.connection_data:
                        alert_manager.connection_data[websocket]["last_heartbeat"] = datetime.now()
                    await websocket.send_json({"type": "heartbeat_ack", "timestamp": datetime.now().isoformat()})
                
                elif message.get("type") == "subscribe":
                    # Subscribe to specific alert types
                    alert_types = message.get("alert_types", [])
                    if websocket in alert_manager.connection_data:
                        alert_manager.connection_data[websocket]["subscriptions"] = alert_types
                    await websocket.send_json({"type": "subscribed", "alert_types": alert_types})
                
                elif message.get("type") == "get_history":
                    # Send alert history
                    limit = message.get("limit", 50)
                    history = list(alert_manager.alert_history)[-limit:]
                    await websocket.send_json({
                        "type": "history",
                        "data": history,
                        "count": len(history)
                    })
                
                elif message.get("type") == "ping":
                    await websocket.send_json({"type": "pong"})
                
            except json.JSONDecodeError:
                # Plain text message
                if data == "ping":
                    await websocket.send_json({"type": "pong"})
                else:
                    logger.warning(f"Unknown message format: {data}")
                    
    except WebSocketDisconnect:
        alert_manager.disconnect(websocket)
        logger.info("WebSocket disconnected")
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
        alert_manager.disconnect(websocket)

# Function to send alert from anywhere in the app
async def send_fraud_alert(alert_data: Dict[str, Any]):
    """
    Helper function to send fraud alerts via WebSocket
    """
    await alert_manager.send_alert(alert_data)

# Function to get connection stats
def get_websocket_stats():
    """
    Get WebSocket connection statistics
    """
    return alert_manager.get_connection_stats()