"""
Response Schemas - Standard API response models
"""

from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List, Generic, TypeVar
from datetime import datetime

T = TypeVar('T')

class APIResponse(BaseModel):
    """Standard API response wrapper"""
    
    success: bool = Field(..., description="Whether request was successful")
    message: str = Field(..., description="Response message")
    data: Optional[Dict[str, Any]] = Field(None, description="Response data")
    error: Optional[str] = Field(None, description="Error message if any")
    timestamp: datetime = Field(default_factory=datetime.now, description="Response timestamp")
    
    class Config:
        json_schema_extra = {
            "example": {
                "success": True,
                "message": "Operation completed successfully",
                "data": {"key": "value"},
                "timestamp": "2024-12-15T10:30:00"
            }
        }

class ErrorResponse(BaseModel):
    """Error response schema"""
    
    success: bool = Field(False, description="Always false for errors")
    message: str = Field(..., description="Error message")
    error_code: Optional[str] = Field(None, description="Error code")
    details: Optional[Dict[str, Any]] = Field(None, description="Error details")
    timestamp: datetime = Field(default_factory=datetime.now, description="Error timestamp")
    
    class Config:
        json_schema_extra = {
            "example": {
                "success": False,
                "message": "Transaction not found",
                "error_code": "NOT_FOUND",
                "timestamp": "2024-12-15T10:30:00"
            }
        }

class PaginatedResponse(BaseModel, Generic[T]):
    """Paginated response wrapper"""
    
    items: List[T] = Field(..., description="List of items")
    total: int = Field(..., description="Total number of items")
    page: int = Field(..., description="Current page number")
    page_size: int = Field(..., description="Items per page")
    total_pages: int = Field(..., description="Total number of pages")
    has_next: bool = Field(..., description="Whether next page exists")
    has_previous: bool = Field(..., description="Whether previous page exists")
    
    class Config:
        json_schema_extra = {
            "example": {
                "items": [],
                "total": 100,
                "page": 1,
                "page_size": 20,
                "total_pages": 5,
                "has_next": True,
                "has_previous": False
            }
        }

class HealthResponse(BaseModel):
    """Health check response"""
    
    status: str = Field(..., description="System status")
    version: str = Field(..., description="API version")
    timestamp: datetime = Field(default_factory=datetime.now, description="Health check timestamp")
    components: Dict[str, bool] = Field(default_factory=dict, description="Component statuses")
    
    class Config:
        json_schema_extra = {
            "example": {
                "status": "healthy",
                "version": "1.0.0",
                "timestamp": "2024-12-15T10:30:00",
                "components": {
                    "database": True,
                    "redis": True,
                    "kafka": True
                }
            }
        }

class DashboardStatsResponse(BaseModel):
    """Dashboard statistics response"""
    
    total_transactions: int = Field(..., description="Total transactions")
    total_alerts: int = Field(..., description="Total alerts")
    fraud_rate: float = Field(..., description="Fraud detection rate")
    avg_risk_score: float = Field(..., description="Average risk score")
    pending_alerts: int = Field(..., description="Pending alerts")
    high_risk_count: int = Field(..., description="High risk transactions")
    
    class Config:
        json_schema_extra = {
            "example": {
                "total_transactions": 10000,
                "total_alerts": 150,
                "fraud_rate": 0.05,
                "avg_risk_score": 0.23,
                "pending_alerts": 25,
                "high_risk_count": 50
            }
        }