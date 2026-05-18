"""
Risk Score Model - Database schema for risk score history
"""

from sqlalchemy import Column, Integer, String, Float, DateTime, JSON, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime

Base = declarative_base()

class RiskScore(Base):
    """
    Risk Score table schema - Stores historical risk scores
    """
    __tablename__ = "risk_scores"
    
    # Primary key
    id = Column(Integer, primary_key=True, index=True)
    
    # Relationships
    transaction_id = Column(String(100), ForeignKey("transactions.transaction_id"), index=True)
    user_id = Column(String(100), index=True)
    
    # Score components
    total_risk_score = Column(Float, nullable=False)
    fraud_probability = Column(Float, nullable=False)
    
    # Individual component scores
    ml_score = Column(Float)
    anomaly_score = Column(Float)
    velocity_score = Column(Float)
    location_score = Column(Float)
    amount_score = Column(Float)
    time_score = Column(Float)
    behavior_score = Column(Float)
    
    # Weights used for calculation
    component_weights = Column(JSON)
    
    # Model information
    model_version = Column(String(50))
    model_name = Column(String(50))
    
    # Feature values at time of scoring
    feature_values = Column(JSON)
    feature_importance = Column(JSON)  # SHAP values
    
    # Risk level and recommendations
    risk_level = Column(String(20))  # minimal, low, medium, high
    recommended_action = Column(String(50))  # allow, monitor, review, block
    
    # Explanation
    explanation = Column(JSON)
    risk_factors = Column(JSON)  # Top contributing factors
    
    # Confidence scores
    confidence_score = Column(Float, default=0.0)
    calibration_score = Column(Float, default=0.0)
    
    # Threshold information
    threshold_used = Column(Float)
    threshold_exceeded = Column(Boolean, default=False)
    
    # Audit information
    created_at = Column(DateTime, default=datetime.now)
    calculated_by = Column(String(100))  # Which service calculated this
    
    # Validation
    is_validated = Column(Boolean, default=False)
    validation_notes = Column(String(500))
    validated_by = Column(String(100))
    validated_at = Column(DateTime)
    
    def to_dict(self):
        """
        Convert model to dictionary
        """
        return {
            "id": self.id,
            "transaction_id": self.transaction_id,
            "user_id": self.user_id,
            "total_risk_score": self.total_risk_score,
            "fraud_probability": self.fraud_probability,
            "risk_level": self.risk_level,
            "recommended_action": self.recommended_action,
            "component_scores": {
                "ml_score": self.ml_score,
                "anomaly_score": self.anomaly_score,
                "velocity_score": self.velocity_score,
                "location_score": self.location_score,
                "amount_score": self.amount_score,
                "time_score": self.time_score
            },
            "explanation": self.explanation,
            "risk_factors": self.risk_factors,
            "created_at": self.created_at.isoformat() if self.created_at else None
        }
    
    def get_top_risk_factors(self, limit: int = 5):
        """
        Get top risk factors that contributed to the score
        """
        if not self.risk_factors:
            return []
        
        factors = self.risk_factors
        if isinstance(factors, list):
            sorted_factors = sorted(factors, key=lambda x: abs(x.get('impact', 0)), reverse=True)
            return sorted_factors[:limit]
        
        return []