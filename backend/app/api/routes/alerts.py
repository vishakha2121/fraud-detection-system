"""
Alert Routes - Manage fraud alerts
"""

from fastapi import APIRouter, Depends, HTTPException, WebSocket, WebSocketDisconnect
from typing import List, Optional
from datetime import datetime
from sqlalchemy.orm import Session
from pydantic import BaseModel

from ...dependencies import get_db, get_redis
from ...schemas.alert_schema import AlertResponse, AlertCreate, AlertUpdate
from ...schemas.response_schema import APIResponse
from ...services.alert_service import AlertService
from ...models.alert import Alert
from ...utils.logger import setup_logger

router = APIRouter()
logger = setup_logger(__name__)
alert_service = AlertService()

# WebSocket connection manager for alerts
class AlertConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []
    
    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)
    
    def disconnect(self, websocket: WebSocket):
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)
    
    async def broadcast(self, message: dict):
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except:
                pass

alert_manager = AlertConnectionManager()

@router.get("/", response_model=List[AlertResponse])
async def get_alerts(
    limit: int = 100,
    offset: int = 0,
    status: Optional[str] = None,
    severity: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """
    Get list of fraud alerts
    """
    query = db.query(Alert)
    
    if status:
        query = query.filter(Alert.status == status)
    
    if severity:
        query = query.filter(Alert.severity == severity)
    
    alerts = query.order_by(Alert.created_at.desc()).offset(offset).limit(limit).all()
    
    return [
        AlertResponse(
            id=alert.id,
            alert_id=alert.alert_id,
            transaction_id=alert.transaction_id,
            risk_score=alert.risk_score,
            severity=alert.severity,
            message=alert.message,
            explanation=alert.explanation,
            status=alert.status,
            created_at=alert.created_at,
            resolved_at=alert.resolved_at,
            resolved_by=alert.resolved_by,
            resolution_note=alert.resolution_note
        ) for alert in alerts
    ]

@router.get("/{alert_id}", response_model=AlertResponse)
async def get_alert(
    alert_id: int,
    db: Session = Depends(get_db)
):
    """
    Get alert by ID
    """
    alert = db.query(Alert).filter(Alert.id == alert_id).first()
    
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")
    
    return AlertResponse(
        id=alert.id,
        alert_id=alert.alert_id,
        transaction_id=alert.transaction_id,
        risk_score=alert.risk_score,
        severity=alert.severity,
        message=alert.message,
        explanation=alert.explanation,
        status=alert.status,
        created_at=alert.created_at,
        resolved_at=alert.resolved_at,
        resolved_by=alert.resolved_by,
        resolution_note=alert.resolution_note
    )

@router.put("/{alert_id}", response_model=AlertResponse)
async def update_alert(
    alert_id: int,
    alert_update: AlertUpdate,
    db: Session = Depends(get_db)
):
    """
    Update alert status (resolve, acknowledge, etc.)
    """
    alert = db.query(Alert).filter(Alert.id == alert_id).first()
    
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")
    
    if alert_update.status:
        alert.status = alert_update.status
        if alert_update.status == "resolved":
            alert.resolved_at = datetime.now()
    
    if alert_update.resolution_note:
        alert.resolution_note = alert_update.resolution_note
    
    db.commit()
    db.refresh(alert)
    
    return AlertResponse(
        id=alert.id,
        alert_id=alert.alert_id,
        transaction_id=alert.transaction_id,
        risk_score=alert.risk_score,
        severity=alert.severity,
        message=alert.message,
        explanation=alert.explanation,
        status=alert.status,
        created_at=alert.created_at,
        resolved_at=alert.resolved_at,
        resolved_by=alert.resolved_by,
        resolution_note=alert.resolution_note
    )

@router.post("/{alert_id}/resolve")
async def resolve_alert(
    alert_id: int,
    resolution_note: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """
    Resolve an alert
    """
    alert = db.query(Alert).filter(Alert.id == alert_id).first()
    
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")
    
    alert.status = "resolved"
    alert.resolved_at = datetime.now()
    if resolution_note:
        alert.resolution_note = resolution_note
    
    db.commit()
    
    return APIResponse(
        success=True,
        message="Alert resolved successfully"
    )

@router.post("/{alert_id}/acknowledge")
async def acknowledge_alert(
    alert_id: int,
    db: Session = Depends(get_db)
):
    """
    Acknowledge an alert
    """
    alert = db.query(Alert).filter(Alert.id == alert_id).first()
    
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")
    
    alert.status = "acknowledged"
    db.commit()
    
    return APIResponse(
        success=True,
        message="Alert acknowledged"
    )

@router.get("/stats/summary")
async def get_alert_stats(
    days: int = 7,
    db: Session = Depends(get_db)
):
    """
    Get alert statistics
    """
    from datetime import datetime, timedelta
    start_date = datetime.now() - timedelta(days=days)
    
    total_alerts = db.query(Alert).filter(
        Alert.created_at >= start_date
    ).count()
    
    resolved_alerts = db.query(Alert).filter(
        Alert.created_at >= start_date,
        Alert.status == "resolved"
    ).count()
    
    high_severity = db.query(Alert).filter(
        Alert.created_at >= start_date,
        Alert.severity == "high"
    ).count()
    
    return APIResponse(
        success=True,
        data={
            "total_alerts": total_alerts,
            "resolved_alerts": resolved_alerts,
            "open_alerts": total_alerts - resolved_alerts,
            "high_severity_alerts": high_severity,
            "resolution_rate": resolved_alerts / total_alerts if total_alerts > 0 else 0,
            "period_days": days
        }
    )

@router.websocket("/ws")
async def websocket_alerts(websocket: WebSocket):
    """
    WebSocket endpoint for real-time alerts
    """
    await alert_manager.connect(websocket)
    try:
        while True:
            # Keep connection alive and listen for messages
            data = await websocket.receive_text()
            if data == "ping":
                await websocket.send_json({"type": "pong"})
    except WebSocketDisconnect:
        alert_manager.disconnect(websocket)
        logger.info("WebSocket disconnected")