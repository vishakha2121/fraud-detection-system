"""
Configuration Settings for Fraud Detection System
"""

from pydantic import Field
from pydantic_settings import BaseSettings
from typing import List, Optional
import os
from dotenv import load_dotenv

load_dotenv()

class Settings(BaseSettings):
    """Application settings"""
    
    # App Configuration
    APP_NAME: str = "Fraud Detection System"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = Field(default=True)
    ENVIRONMENT: str = Field(default="development")
    
    # Server Configuration
    HOST: str = Field(default="0.0.0.0")
    PORT: int = Field(default=8000)
    
    # Database Configuration
    DB_HOST: str = Field(default="localhost")
    DB_PORT: int = Field(default=5432)
    DB_NAME: str = Field(default="fraud_detection")
    DB_USER: str = Field(default="postgres")
    DB_PASSWORD: str = Field(default="postgres123")
    
    @property
    def DATABASE_URL(self) -> str:
        return f"postgresql://{self.DB_USER}:{self.DB_PASSWORD}@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"
    
    # Redis Configuration
    REDIS_HOST: str = Field(default="localhost")
    REDIS_PORT: int = Field(default=6379)
    REDIS_DB: int = Field(default=0)
    
    @property
    def REDIS_URL(self) -> str:
        return f"redis://{self.REDIS_HOST}:{self.REDIS_PORT}/{self.REDIS_DB}"
    
    # Kafka Configuration
    KAFKA_BOOTSTRAP_SERVERS: str = Field(default="localhost:9092")
    KAFKA_TOPIC_TRANSACTIONS: str = "transactions"
    KAFKA_TOPIC_ALERTS: str = "alerts"
    KAFKA_TOPIC_SCORES: str = "risk_scores"
    KAFKA_CONSUMER_GROUP: str = "fraud-detection-group"
    
    # ML Model Configuration
    MODEL_PATH: str = "backend/app/ml/saved_models"
    XGBOOST_MODEL_FILE: str = "xgboost_model.pkl"
    LIGHTGBM_MODEL_FILE: str = "lightgbm_model.pkl"
    SCALER_FILE: str = "scaler.pkl"
    
    # Fraud Detection Settings
    FRAUD_THRESHOLD: float = Field(default=0.7)
    HIGH_RISK_THRESHOLD: float = 0.8
    MEDIUM_RISK_THRESHOLD: float = 0.5
    LOW_RISK_THRESHOLD: float = 0.3
    
    # Feature Engineering
    FEATURE_COLUMNS: List[str] = [
        "amount", "transaction_type", "location", "device_id",
        "ip_address", "time_of_day", "day_of_week", "transaction_hour",
        "avg_transaction_amount_7d", "transaction_count_24h",
        "velocity_1h", "velocity_24h", "distance_from_home",
        "is_international", "payment_method", "merchant_category"
    ]
    
    # Alert Configuration
    ALERT_RETENTION_DAYS: int = 30
    MAX_ALERTS_PER_DAY: int = 1000
    
    # API Rate Limiting
    RATE_LIMIT_REQUESTS: int = 100
    RATE_LIMIT_PERIOD: int = 60
    
    # Logging
    LOG_LEVEL: str = Field(default="INFO")
    LOG_FILE: str = "fraud_detection.log"
    
    # Security
    SECRET_KEY: str = Field(default="your-secret-key-here")
    API_KEY_HEADER: str = "X-API-Key"
    
    # External APIs
    GEMINI_API_KEY: Optional[str] = Field(default=None)
    
    @property
    def CORS_ORIGINS(self) -> List[str]:
        """Get CORS origins from environment variable or return defaults"""
        cors_env = os.getenv("CORS_ORIGINS", "")
        if cors_env:
            return [origin.strip() for origin in cors_env.split(",")]
        return ["http://localhost:3000", "http://localhost:3001"]
    
    class Config:
        env_file = ".env"
        case_sensitive = True
        extra = "ignore"

# Create global settings object
settings = Settings()

# Validate required directories
os.makedirs(settings.MODEL_PATH, exist_ok=True)