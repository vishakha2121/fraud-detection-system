"""
Transaction Model - Database schema for transactions
"""

from sqlalchemy import Column, Integer, String, Float, DateTime, Boolean, JSON, Index
from sqlalchemy.ext.declarative import declarative_base
from datetime import datetime

Base = declarative_base()

class Transaction(Base):
    """
    Transaction table schema
    """
    __tablename__ = "transactions"
    
    # Primary key
    id = Column(Integer, primary_key=True, index=True)
    transaction_id = Column(String(100), unique=True, index=True, nullable=False)
    
    # Transaction details
    amount = Column(Float, nullable=False)
    transaction_type = Column(String(50), nullable=False)
    location = Column(String(200))
    device_id = Column(String(200))
    ip_address = Column(String(50))
    user_id = Column(String(100), index=True)
    
    # Payment information
    payment_method = Column(String(50), default="credit_card")
    merchant_category = Column(String(100))
    merchant_name = Column(String(200))
    
    # Time information
    timestamp = Column(DateTime, default=datetime.now, index=True)
    time_of_day = Column(Integer)  # Hour (0-23)
    day_of_week = Column(Integer)  # 0-6 (Monday-Sunday)
    is_weekend = Column(Boolean, default=False)
    is_holiday = Column(Boolean, default=False)
    
    # Risk assessment
    risk_score = Column(Float, default=0.0)
    fraud_probability = Column(Float, default=0.0)
    is_fraud = Column(Boolean, default=False)
    predicted_fraud = Column(Boolean, default=False)
    risk_level = Column(String(20), default="low")  # minimal, low, medium, high
    
    # Model information
    model_used = Column(String(50))  # xgboost, lightgbm, ensemble, fallback
    individual_predictions = Column(JSON)  # Store individual model predictions
    
    # Explanation
    explanation = Column(JSON)  # Store SHAP explanation
    risk_factors = Column(JSON)  # Store identified risk factors
    
    # Velocity metrics
    velocity_1h = Column(Integer, default=0)
    velocity_24h = Column(Integer, default=0)
    avg_transaction_amount_7d = Column(Float)
    transaction_count_24h = Column(Integer, default=0)
    
    # Location and device
    is_international = Column(Boolean, default=False)
    is_new_device = Column(Boolean, default=False)
    is_new_location = Column(Boolean, default=False)
    is_vpn_used = Column(Boolean, default=False)
    
    # Metadata
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)
    manually_flagged = Column(Boolean, default=False)
    notes = Column(String(500))
    
    # Indexes for better query performance
    __table_args__ = (
        Index('idx_user_timestamp', 'user_id', 'timestamp'),
        Index('idx_risk_score', 'risk_score', 'timestamp'),
        Index('idx_is_fraud', 'is_fraud', 'timestamp'),
    )
    
    def to_dict(self):
        """
        Convert model to dictionary
        """
        return {
            "id": self.id,
            "transaction_id": self.transaction_id,
            "amount": self.amount,
            "transaction_type": self.transaction_type,
            "location": self.location,
            "device_id": self.device_id,
            "ip_address": self.ip_address,
            "user_id": self.user_id,
            "payment_method": self.payment_method,
            "merchant_category": self.merchant_category,
            "timestamp": self.timestamp.isoformat() if self.timestamp else None,
            "risk_score": self.risk_score,
            "fraud_probability": self.fraud_probability,
            "is_fraud": self.is_fraud,
            "risk_level": self.risk_level,
            "explanation": self.explanation,
            "velocity_1h": self.velocity_1h,
            "velocity_24h": self.velocity_24h
        }