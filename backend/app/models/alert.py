"""
Alert Model - Database schema for fraud alerts
"""

from sqlalchemy import Column, Integer, String, Float, DateTime, Boolean, JSON, Text
from sqlalchemy.ext.declarative import declarative_base
from datetime import datetime

Base = declarative_base()

class Alert(Base):
    """
    Alert table schema for fraud notifications
    """
    __tablename__ = "alerts"
    
    # Primary key
    id = Column(Integer, primary_key=True, index=True)
    alert_id = Column(String(100), unique=True, index=True, nullable=False)
    
    # Related transaction
    transaction_id = Column(String(100), index=True, nullable=False)
    user_id = Column(String(100), index=True)
    
    # Alert details
    risk_score = Column(Float, nullable=False)
    severity = Column(String(20), nullable=False)  # high, medium, low
    alert_type = Column(String(50), default="fraud_detection")  # fraud, anomaly, threshold
    
    # Alert content
    title = Column(String(200))
    message = Column(Text, nullable=False)
    description = Column(Text)
    explanation = Column(JSON)  # Detailed explanation of why alert was triggered
    
    # Risk factors that triggered the alert
    triggering_factors = Column(JSON)  # List of factors that caused this alert
    contributing_features = Column(JSON)  # SHAP values or feature contributions
    
    # Alert status
    status = Column(String(20), default="pending")  # pending, acknowledged, resolved, dismissed
    priority = Column(Integer, default=1)  # 1-5, 5 being highest
    
    # Resolution information
    resolved_at = Column(DateTime)
    resolved_by = Column(String(100))
    resolution_note = Column(Text)
    resolution_action = Column(String(50))  # blocked, reviewed, allowed
    
    # Notification tracking
    notified_via = Column(JSON)  # ['email', 'websocket', 'webhook']
    notification_sent_at = Column(DateTime)
    
    # Escalation
    escalation_level = Column(Integer, default=0)
    escalated_at = Column(DateTime)
    escalated_to = Column(String(100))
    
    # Metadata
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)
    auto_resolved = Column(Boolean, default=False)
    
    # Additional context
    context_data = Column(JSON)  # Additional contextual information
    tags = Column(JSON)  # Tags for categorization
    
    def to_dict(self):
        """
        Convert model to dictionary
        """
        return {
            "id": self.id,
            "alert_id": self.alert_id,
            "transaction_id": self.transaction_id,
            "user_id": self.user_id,
            "risk_score": self.risk_score,
            "severity": self.severity,
            "alert_type": self.alert_type,
            "title": self.title,
            "message": self.message,
            "description": self.description,
            "explanation": self.explanation,
            "triggering_factors": self.triggering_factors,
            "status": self.status,
            "priority": self.priority,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "resolved_at": self.resolved_at.isoformat() if self.resolved_at else None,
            "resolution_note": self.resolution_note
        }
    
    @property
    def is_resolved(self):
        """Check if alert is resolved"""
        return self.status == "resolved"
    
    @property
    def time_to_resolution(self):
        """Calculate time taken to resolve alert"""
        if self.resolved_at and self.created_at:
            return (self.resolved_at - self.created_at).total_seconds()
        return None