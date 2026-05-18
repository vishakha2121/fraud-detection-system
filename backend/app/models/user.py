"""
User Model - Database schema for users
"""

from sqlalchemy import Column, Integer, String, Float, DateTime, Boolean, JSON, Text
from sqlalchemy.ext.declarative import declarative_base
from datetime import datetime

Base = declarative_base()

class User(Base):
    """
    User table schema - Stores user information and risk profiles
    """
    __tablename__ = "users"
    
    # Primary key
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(String(100), unique=True, index=True, nullable=False)
    
    # Basic information
    email = Column(String(200), unique=True, index=True)
    phone_number = Column(String(20))
    full_name = Column(String(200))
    
    # Account information
    account_type = Column(String(50), default="standard")  # standard, premium, business
    account_status = Column(String(20), default="active")  # active, suspended, blocked
    account_created_at = Column(DateTime, default=datetime.now)
    account_verified_at = Column(DateTime)
    
    # Risk profile
    user_risk_score = Column(Float, default=0.0)
    user_risk_level = Column(String(20), default="low")  # low, medium, high
    risk_profile = Column(JSON)  # Detailed risk profile
    
    # Behavioral metrics
    avg_transaction_amount = Column(Float, default=0.0)
    total_transaction_count = Column(Integer, default=0)
    fraud_count = Column(Integer, default=0)
    fraud_rate = Column(Float, default=0.0)
    
    # Velocity limits
    daily_transaction_limit = Column(Integer, default=100)
    daily_amount_limit = Column(Float, default=50000.0)
    current_daily_count = Column(Integer, default=0)
    current_daily_amount = Column(Float, default=0.0)
    
    # Location information
    registered_country = Column(String(100))
    registered_city = Column(String(100))
    common_locations = Column(JSON)  # List of common transaction locations
    
    # Device information
    registered_devices = Column(JSON)  # List of device IDs
    trusted_devices = Column(JSON)
    
    # Payment methods
    saved_payment_methods = Column(JSON)  # Masked payment method info
    default_payment_method = Column(String(50))
    
    # Trust scores
    trust_score = Column(Float, default=0.5)  # 0-1, 1 being most trusted
    reputation_score = Column(Float, default=0.5)
    verification_level = Column(Integer, default=0)  # 0-3
    
    # Security flags
    is_verified = Column(Boolean, default=False)
    is_trusted = Column(Boolean, default=False)
    is_blacklisted = Column(Boolean, default=False)
    has_2fa_enabled = Column(Boolean, default=False)
    
    # Alert preferences
    alert_preferences = Column(JSON)  # Email, SMS, WebSocket notifications
    
    # Audit information
    last_login_at = Column(DateTime)
    last_transaction_at = Column(DateTime)
    last_risk_assessment_at = Column(DateTime)
    
    # Metadata
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)
    notes = Column(Text)
    tags = Column(JSON)
    
    def to_dict(self, include_sensitive: bool = False):
        """
        Convert model to dictionary
        """
        data = {
            "id": self.id,
            "user_id": self.user_id,
            "email": self.email if include_sensitive else self.mask_email(),
            "full_name": self.full_name,
            "account_type": self.account_type,
            "account_status": self.account_status,
            "account_created_at": self.account_created_at.isoformat() if self.account_created_at else None,
            "user_risk_score": self.user_risk_score,
            "user_risk_level": self.user_risk_level,
            "total_transaction_count": self.total_transaction_count,
            "fraud_count": self.fraud_count,
            "fraud_rate": self.fraud_rate,
            "trust_score": self.trust_score,
            "verification_level": self.verification_level,
            "is_verified": self.is_verified,
            "is_trusted": self.is_trusted,
            "is_blacklisted": self.is_blacklisted,
            "last_login_at": self.last_login_at.isoformat() if self.last_login_at else None,
            "last_transaction_at": self.last_transaction_at.isoformat() if self.last_transaction_at else None
        }
        
        if include_sensitive:
            data["phone_number"] = self.phone_number
            data["saved_payment_methods"] = self.saved_payment_methods
        
        return data
    
    def mask_email(self):
        """
        Mask email for privacy
        """
        if not self.email:
            return None
        parts = self.email.split('@')
        if len(parts) == 2:
            return f"{parts[0][:3]}***@{parts[1]}"
        return self.email
    
    def update_risk_profile(self, new_transaction):
        """
        Update user risk profile based on new transaction
        """
        # Update transaction count
        self.total_transaction_count += 1
        
        # Update average amount
        if self.total_transaction_count == 1:
            self.avg_transaction_amount = new_transaction.get('amount', 0)
        else:
            self.avg_transaction_amount = (
                (self.avg_transaction_amount * (self.total_transaction_count - 1) + 
                 new_transaction.get('amount', 0)) / self.total_transaction_count
            )
        
        # Update fraud count
        if new_transaction.get('is_fraud', False):
            self.fraud_count += 1
            self.fraud_rate = self.fraud_count / self.total_transaction_count
        
        # Update risk score
        self.user_risk_score = min(
            1.0, 
            self.fraud_rate * 0.6 + 
            (1 - self.trust_score) * 0.4
        )
        
        # Update risk level
        if self.user_risk_score >= 0.7:
            self.user_risk_level = "high"
        elif self.user_risk_score >= 0.4:
            self.user_risk_level = "medium"
        else:
            self.user_risk_level = "low"
        
        # Update last transaction time
        self.last_transaction_at = datetime.now()
        self.last_risk_assessment_at = datetime.now()
    
    def can_process_transaction(self, amount: float) -> tuple:
        """
        Check if user can process a transaction based on limits
        """
        # Check daily limits
        if self.current_daily_count >= self.daily_transaction_limit:
            return False, "Daily transaction limit exceeded"
        
        if self.current_daily_amount + amount > self.daily_amount_limit:
            return False, "Daily amount limit exceeded"
        
        # Check account status
        if self.account_status != "active":
            return False, "Account is not active"
        
        if self.is_blacklisted:
            return False, "Account is blacklisted"
        
        return True, "Transaction allowed"