"""
Transaction Schemas - Pydantic models for transaction data
"""

from pydantic import BaseModel, Field, validator
from typing import Optional, List, Dict, Any
from datetime import datetime
from enum import Enum

class TransactionType(str, Enum):
    ONLINE = "online"
    IN_STORE = "in_store"
    ATM = "atm"
    WIRE_TRANSFER = "wire_transfer"

class PaymentMethod(str, Enum):
    CREDIT_CARD = "credit_card"
    DEBIT_CARD = "debit_card"
    PAYPAL = "paypal"
    CRYPTO = "crypto"
    BANK_TRANSFER = "bank_transfer"

class RiskLevel(str, Enum):
    MINIMAL = "minimal"
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"

class TransactionCreate(BaseModel):
    """Schema for creating a new transaction"""
    
    transaction_id: Optional[str] = Field(None, description="Unique transaction ID")
    amount: float = Field(..., gt=0, description="Transaction amount")
    transaction_type: TransactionType = Field(..., description="Type of transaction")
    location: Optional[str] = Field(None, description="Transaction location")
    device_id: Optional[str] = Field(None, description="Device identifier")
    ip_address: Optional[str] = Field(None, description="IP address")
    user_id: Optional[str] = Field(None, description="User identifier")
    payment_method: Optional[PaymentMethod] = Field(PaymentMethod.CREDIT_CARD, description="Payment method")
    merchant_category: Optional[str] = Field(None, description="Merchant category")
    merchant_name: Optional[str] = Field(None, description="Merchant name")
    timestamp: Optional[datetime] = Field(default_factory=datetime.now, description="Transaction timestamp")
    
    # Optional velocity metrics (would be calculated in production)
    velocity_1h: Optional[int] = Field(0, description="Transactions in last hour")
    velocity_24h: Optional[int] = Field(0, description="Transactions in last 24 hours")
    avg_transaction_amount_7d: Optional[float] = Field(None, description="Average amount last 7 days")
    
    @validator('amount')
    def validate_amount(cls, v):
        if v > 1000000:
            raise ValueError('Amount exceeds maximum limit of $1,000,000')
        return v
    
    @validator('ip_address')
    def validate_ip(cls, v):
        if v:
            import re
            ip_pattern = r'^(\d{1,3}\.){3}\d{1,3}$'
            if not re.match(ip_pattern, v):
                raise ValueError('Invalid IP address format')
        return v
    
    class Config:
        json_schema_extra = {
            "example": {
                "amount": 500.00,
                "transaction_type": "online",
                "location": "New York, USA",
                "device_id": "device_12345",
                "ip_address": "192.168.1.100",
                "user_id": "user_001",
                "payment_method": "credit_card",
                "merchant_category": "retail"
            }
        }

class TransactionScore(BaseModel):
    """Schema for transaction scoring response"""
    
    transaction_id: str = Field(..., description="Transaction ID")
    risk_score: float = Field(..., ge=0, le=1, description="Risk score (0-1)")
    is_fraud: bool = Field(..., description="Whether flagged as fraud")
    fraud_probability: float = Field(..., ge=0, le=1, description="Fraud probability")
    risk_level: RiskLevel = Field(..., description="Risk level category")
    explanation: Dict[str, Any] = Field(default_factory=dict, description="Explanation of score")
    processing_time_ms: Optional[float] = Field(None, description="Processing time in milliseconds")
    timestamp: datetime = Field(default_factory=datetime.now, description="Scoring timestamp")
    
    class Config:
        json_schema_extra = {
            "example": {
                "transaction_id": "TXN_20241215_ABC123",
                "risk_score": 0.85,
                "is_fraud": True,
                "fraud_probability": 0.85,
                "risk_level": "high",
                "explanation": {
                    "risk_factors": ["high_amount", "unusual_location"]
                },
                "timestamp": "2024-12-15T10:30:00"
            }
        }

class TransactionResponse(BaseModel):
    """Schema for transaction response"""
    
    id: int = Field(..., description="Database ID")
    transaction_id: str = Field(..., description="Transaction ID")
    amount: float = Field(..., description="Transaction amount")
    transaction_type: str = Field(..., description="Type of transaction")
    location: Optional[str] = Field(None, description="Transaction location")
    device_id: Optional[str] = Field(None, description="Device identifier")
    ip_address: Optional[str] = Field(None, description="IP address")
    user_id: Optional[str] = Field(None, description="User identifier")
    risk_score: float = Field(..., description="Risk score")
    is_fraud: bool = Field(..., description="Whether fraudulent")
    fraud_probability: float = Field(..., description="Fraud probability")
    timestamp: datetime = Field(..., description="Transaction timestamp")
    explanation: Optional[Dict] = Field(None, description="Explanation")
    
    class Config:
        from_attributes = True

class TransactionFilter(BaseModel):
    """Schema for filtering transactions"""
    
    user_id: Optional[str] = Field(None, description="Filter by user ID")
    start_date: Optional[datetime] = Field(None, description="Start date filter")
    end_date: Optional[datetime] = Field(None, description="End date filter")
    min_amount: Optional[float] = Field(None, description="Minimum amount")
    max_amount: Optional[float] = Field(None, description="Maximum amount")
    min_risk_score: Optional[float] = Field(None, ge=0, le=1, description="Minimum risk score")
    is_fraud: Optional[bool] = Field(None, description="Filter by fraud status")
    transaction_type: Optional[TransactionType] = Field(None, description="Filter by transaction type")
    limit: int = Field(100, ge=1, le=1000, description="Results limit")
    offset: int = Field(0, ge=0, description="Results offset")