"""
Alert Service - Create and manage fraud alerts
"""

from typing import Dict, Any, List, Optional
from datetime import datetime
import uuid
from sqlalchemy.orm import Session

from ..models.alert import Alert
from ..utils.database import get_db_session
from ..utils.logger import setup_logger
from ..config import settings

logger = setup_logger(__name__)

class AlertService:
    """
    Service for creating and managing fraud alerts
    """
    
    def __init__(self):
        self.alert_cache = []
        self.max_cache_size = 1000
    
    async def create_alert(self, transaction_id: str, risk_score: float, 
                          explanation: Dict[str, Any]) -> Alert:
        """
        Create a new fraud alert
        """
        try:
            # Determine severity based on risk score
            if risk_score >= settings.HIGH_RISK_THRESHOLD:
                severity = "high"
                priority = 5
            elif risk_score >= settings.MEDIUM_RISK_THRESHOLD:
                severity = "medium"
                priority = 3
            else:
                severity = "low"
                priority = 1
            
            # Generate alert message
            message = self._generate_alert_message(risk_score, explanation)
            
            # Create alert object
            alert = Alert(
                alert_id=str(uuid.uuid4()),
                transaction_id=transaction_id,
                risk_score=risk_score,
                severity=severity,
                message=message,
                explanation=explanation,
                status="pending",
                priority=priority,
                created_at=datetime.now()
            )
            
            # Save to database
            db = get_db_session()
            db.add(alert)
            db.commit()
            db.refresh(alert)
            db.close()
            
            # Add to cache
            self.alert_cache.append({
                'id': alert.id,
                'alert_id': alert.alert_id,
                'transaction_id': alert.transaction_id,
                'risk_score': alert.risk_score,
                'severity': alert.severity,
                'message': alert.message,
                'created_at': alert.created_at.isoformat()
            })
            
            # Trim cache
            if len(self.alert_cache) > self.max_cache_size:
                self.alert_cache = self.alert_cache[-self.max_cache_size:]
            
            logger.info(f"Alert created: {alert.alert_id} - {severity} risk")
            
            return alert
            
        except Exception as e:
            logger.error(f"Error creating alert: {e}")
            raise
    
    def _generate_alert_message(self, risk_score: float, explanation: Dict) -> str:
        """
        Generate human-readable alert message
        """
        if risk_score >= 0.8:
            return f"URGENT: High risk transaction detected (score: {risk_score:.2f}). Immediate action required."
        elif risk_score >= 0.6:
            return f"WARNING: Suspicious transaction detected (score: {risk_score:.2f}). Review required."
        else:
            return f"INFO: Unusual transaction pattern detected (score: {risk_score:.2f}). Monitor transaction."
    
    async def get_alerts(self, limit: int = 100, offset: int = 0, 
                        status: Optional[str] = None) -> List[Dict]:
        """
        Get list of alerts
        """
        db = get_db_session()
        query = db.query(Alert)
        
        if status:
            query = query.filter(Alert.status == status)
        
        alerts = query.order_by(Alert.created_at.desc()).offset(offset).limit(limit).all()
        db.close()
        
        return [self._alert_to_dict(alert) for alert in alerts]
    
    async def update_alert(self, alert_id: int, update_data: Dict) -> Dict:
        """
        Update an alert
        """
        db = get_db_session()
        alert = db.query(Alert).filter(Alert.id == alert_id).first()
        
        if not alert:
            db.close()
            return None
        
        if 'status' in update_data:
            alert.status = update_data['status']
            if update_data['status'] == 'resolved':
                alert.resolved_at = datetime.now()
        
        if 'resolution_note' in update_data:
            alert.resolution_note = update_data['resolution_note']
        
        if 'resolved_by' in update_data:
            alert.resolved_by = update_data['resolved_by']
        
        db.commit()
        db.refresh(alert)
        db.close()
        
        return self._alert_to_dict(alert)
    
    async def resolve_alert(self, alert_id: int, resolution_note: str = "", 
                           resolved_by: str = "system") -> Dict:
        """
        Resolve an alert
        """
        return await self.update_alert(alert_id, {
            'status': 'resolved',
            'resolution_note': resolution_note,
            'resolved_by': resolved_by
        })
    
    async def get_alert_stats(self) -> Dict:
        """
        Get alert statistics
        """
        db = get_db_session()
        
        total = db.query(Alert).count()
        pending = db.query(Alert).filter(Alert.status == "pending").count()
        resolved = db.query(Alert).filter(Alert.status == "resolved").count()
        acknowledged = db.query(Alert).filter(Alert.status == "acknowledged").count()
        
        high_severity = db.query(Alert).filter(Alert.severity == "high").count()
        medium_severity = db.query(Alert).filter(Alert.severity == "medium").count()
        low_severity = db.query(Alert).filter(Alert.severity == "low").count()
        
        db.close()
        
        return {
            'total_alerts': total,
            'pending_alerts': pending,
            'resolved_alerts': resolved,
            'acknowledged_alerts': acknowledged,
            'severity_breakdown': {
                'high': high_severity,
                'medium': medium_severity,
                'low': low_severity
            },
            'resolution_rate': resolved / total if total > 0 else 0
        }
    
    def _alert_to_dict(self, alert: Alert) -> Dict:
        """
        Convert alert to dictionary
        """
        return {
            'id': alert.id,
            'alert_id': alert.alert_id,
            'transaction_id': alert.transaction_id,
            'risk_score': alert.risk_score,
            'severity': alert.severity,
            'message': alert.message,
            'explanation': alert.explanation,
            'status': alert.status,
            'priority': alert.priority,
            'created_at': alert.created_at.isoformat() if alert.created_at else None,
            'resolved_at': alert.resolved_at.isoformat() if alert.resolved_at else None,
            'resolved_by': alert.resolved_by,
            'resolution_note': alert.resolution_note
        }
    
    def get_recent_alerts(self, limit: int = 10) -> List[Dict]:
        """
        Get recent alerts from cache
        """
        return self.alert_cache[-limit:]