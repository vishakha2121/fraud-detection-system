"""
Alert Schemas - Pydantic models for alert data
"""

from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List
from datetime import datetime
from enum import Enum

class AlertSeverity(str, Enum):
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"

class AlertStatus(str, Enum):
    PENDING = "pending"
    ACKNOWLEDGED = "acknowledged"
    RESOLVED = "resolved"
    DISMISSED = "dismissed"

class AlertType(str, Enum):
    FRAUD = "fraud"
    ANOMALY = "anomaly"
    THRESHOLD = "threshold"
    VELOCITY = "velocity"

class AlertCreate(BaseModel):
    """Schema for creating an alert"""
    
    transaction_id: str = Field(..., description="Related transaction ID")
    risk_score: float = Field(..., ge=0, le=1, description="Risk score that triggered alert")
    severity: AlertSeverity = Field(..., description="Alert severity")
    message: str = Field(..., description="Alert message")
    explanation: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Alert explanation")
    alert_type: AlertType = Field(AlertType.FRAUD, description="Type of alert")
    priority: int = Field(1, ge=1, le=5, description="Alert priority (1-5)")
    
    class Config:
        json_schema_extra = {
            "example": {
                "transaction_id": "TXN_20241215_ABC123",
                "risk_score": 0.85,
                "severity": "high",
                "message": "High risk transaction detected",
                "alert_type": "fraud",
                "priority": 5
            }
        }

class AlertResponse(BaseModel):
    """Schema for alert response"""
    
    id: int = Field(..., description="Alert ID")
    alert_id: str = Field(..., description="Unique alert identifier")
    transaction_id: str = Field(..., description="Transaction ID")
    risk_score: float = Field(..., description="Risk score")
    severity: str = Field(..., description="Alert severity")
    message: str = Field(..., description="Alert message")
    explanation: Optional[Dict] = Field(None, description="Alert explanation")
    status: str = Field(..., description="Alert status")
    priority: int = Field(..., description="Alert priority")
    created_at: datetime = Field(..., description="Creation timestamp")
    resolved_at: Optional[datetime] = Field(None, description="Resolution timestamp")
    resolved_by: Optional[str] = Field(None, description="Who resolved the alert")
    resolution_note: Optional[str] = Field(None, description="Resolution notes")
    
    class Config:
        from_attributes = True

class AlertUpdate(BaseModel):
    """Schema for updating an alert"""
    
    status: Optional[AlertStatus] = Field(None, description="New alert status")
    resolution_note: Optional[str] = Field(None, description="Resolution note")
    resolved_by: Optional[str] = Field(None, description="Who is resolving")
    
    class Config:
        json_schema_extra = {
            "example": {
                "status": "resolved",
                "resolution_note": "False positive - reviewed and approved",
                "resolved_by": "admin@example.com"
            }
        }

class AlertStats(BaseModel):
    """Schema for alert statistics"""
    
    total_alerts: int = Field(..., description="Total alerts")
    pending_alerts: int = Field(..., description="Pending alerts")
    resolved_alerts: int = Field(..., description="Resolved alerts")
    high_severity: int = Field(..., description="High severity alerts")
    medium_severity: int = Field(..., description="Medium severity alerts")
    low_severity: int = Field(..., description="Low severity alerts")
    resolution_rate: float = Field(..., description="Alert resolution rate")
    
    class Config:
        json_schema_extra = {
            "example": {
                "total_alerts": 150,
                "pending_alerts": 25,
                "resolved_alerts": 125,
                "high_severity": 10,
                "medium_severity": 45,
                "low_severity": 95,
                "resolution_rate": 0.833
            }
        }