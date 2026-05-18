"""
Dashboard Routes - Analytics and statistics
"""

from fastapi import APIRouter, Depends, HTTPException
from typing import List, Dict, Any
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from sqlalchemy import func, and_

from ...dependencies import get_db, get_redis
from ...schemas.response_schema import APIResponse
from ...models.transaction import Transaction
from ...models.alert import Alert
from ...models.risk_score import RiskScore
from ...utils.logger import setup_logger
from ...services.dashboard_service import DashboardService

router = APIRouter()
logger = setup_logger(__name__)
dashboard_service = DashboardService()

@router.get("/stats")
async def get_dashboard_stats(
    db: Session = Depends(get_db)
):
    """
    Get main dashboard statistics
    """
    stats = await dashboard_service.get_stats()
    return APIResponse(success=True, data=stats)

@router.get("/charts/transaction-trend")
async def get_transaction_trend(
    days: int = 7,
    db: Session = Depends(get_db)
):
    """
    Get transaction trend data for charts
    """
    start_date = datetime.now() - timedelta(days=days)
    
    # Get daily transaction counts
    daily_data = db.query(
        func.date(Transaction.timestamp).label('date'),
        func.count(Transaction.id).label('total'),
        func.sum(func.cast(Transaction.is_fraud, func.Integer)).label('fraudulent')
    ).filter(
        Transaction.timestamp >= start_date
    ).group_by(
        func.date(Transaction.timestamp)
    ).order_by(
        func.date(Transaction.timestamp)
    ).all()
    
    dates = [str(row.date) for row in daily_data]
    total_counts = [row.total for row in daily_data]
    fraud_counts = [row.fraudulent or 0 for row in daily_data]
    
    return APIResponse(
        success=True,
        data={
            "labels": dates,
            "datasets": [
                {
                    "label": "Total Transactions",
                    "data": total_counts,
                    "borderColor": "#3b82f6",
                    "backgroundColor": "rgba(59, 130, 246, 0.1)"
                },
                {
                    "label": "Fraudulent Transactions",
                    "data": fraud_counts,
                    "borderColor": "#ef4444",
                    "backgroundColor": "rgba(239, 68, 68, 0.1)"
                }
            ]
        }
    )

@router.get("/charts/risk-distribution")
async def get_risk_distribution(
    db: Session = Depends(get_db)
):
    """
    Get risk score distribution
    """
    # Categorize risk scores
    low_risk = db.query(Transaction).filter(
        Transaction.risk_score < 0.3
    ).count()
    
    medium_risk = db.query(Transaction).filter(
        and_(
            Transaction.risk_score >= 0.3,
            Transaction.risk_score < 0.7
        )
    ).count()
    
    high_risk = db.query(Transaction).filter(
        Transaction.risk_score >= 0.7
    ).count()
    
    return APIResponse(
        success=True,
        data={
            "labels": ["Low Risk (<0.3)", "Medium Risk (0.3-0.7)", "High Risk (>0.7)"],
            "datasets": [{
                "data": [low_risk, medium_risk, high_risk],
                "backgroundColor": ["#10b981", "#f59e0b", "#ef4444"],
                "borderWidth": 1
            }]
        }
    )

@router.get("/charts/top-fraud-types")
async def get_top_fraud_types(
    limit: int = 5,
    db: Session = Depends(get_db)
):
    """
    Get most common fraud types
    """
    fraud_by_type = db.query(
        Transaction.transaction_type,
        func.count(Transaction.id).label('count')
    ).filter(
        Transaction.is_fraud == True
    ).group_by(
        Transaction.transaction_type
    ).order_by(
        func.count(Transaction.id).desc()
    ).limit(limit).all()
    
    return APIResponse(
        success=True,
        data={
            "labels": [row[0] for row in fraud_by_type],
            "values": [row[1] for row in fraud_by_type]
        }
    )

@router.get("/charts/recent-alerts")
async def get_recent_alerts(
    limit: int = 10,
    db: Session = Depends(get_db)
):
    """
    Get recent alerts for the dashboard
    """
    recent_alerts = db.query(Alert).order_by(
        Alert.created_at.desc()
    ).limit(limit).all()
    
    alerts_data = [
        {
            "id": alert.id,
            "alert_id": alert.alert_id,
            "severity": alert.severity,
            "message": alert.message,
            "created_at": alert.created_at.isoformat(),
            "status": alert.status
        }
        for alert in recent_alerts
    ]
    
    return APIResponse(success=True, data=alerts_data)

@router.get("/metrics/performance")
async def get_performance_metrics(
    days: int = 30,
    db: Session = Depends(get_db)
):
    """
    Get model performance metrics
    """
    start_date = datetime.now() - timedelta(days=days)
    
    # Calculate metrics from actual vs predicted
    transactions = db.query(Transaction).filter(
        Transaction.timestamp >= start_date
    ).all()
    
    if not transactions:
        return APIResponse(
            success=True,
            data={
                "accuracy": 0,
                "precision": 0,
                "recall": 0,
                "f1_score": 0,
                "total_predictions": 0
            }
        )
    
    # Calculate confusion matrix
    tp = sum(1 for t in transactions if t.is_fraud and t.predicted_fraud)
    fp = sum(1 for t in transactions if not t.is_fraud and t.predicted_fraud)
    tn = sum(1 for t in transactions if not t.is_fraud and not t.predicted_fraud)
    fn = sum(1 for t in transactions if t.is_fraud and not t.predicted_fraud)
    
    accuracy = (tp + tn) / (tp + tn + fp + fn) if (tp + tn + fp + fn) > 0 else 0
    precision = tp / (tp + fp) if (tp + fp) > 0 else 0
    recall = tp / (tp + fn) if (tp + fn) > 0 else 0
    f1_score = 2 * (precision * recall) / (precision + recall) if (precision + recall) > 0 else 0
    
    return APIResponse(
        success=True,
        data={
            "accuracy": round(accuracy, 4),
            "precision": round(precision, 4),
            "recall": round(recall, 4),
            "f1_score": round(f1_score, 4),
            "total_predictions": len(transactions),
            "true_positives": tp,
            "false_positives": fp,
            "true_negatives": tn,
            "false_negatives": fn
        }
    )

@router.get("/realtime")
async def get_realtime_stats(
    redis_client = Depends(get_redis)
):
    """
    Get real-time statistics
    """
    # Get recent transactions from cache
    recent_scores = redis_client.lrange("recent_scores", 0, 99)
    
    stats = {
        "transactions_last_minute": len(recent_scores),
        "avg_risk_score": 0,
        "high_risk_count": 0,
        "timestamp": datetime.now().isoformat()
    }
    
    if recent_scores:
        scores = []
        for score_str in recent_scores:
            try:
                import json
                score_data = json.loads(score_str)
                score = score_data.get("risk_score", 0)
                scores.append(score)
                if score > 0.7:
                    stats["high_risk_count"] += 1
            except:
                pass
        
        if scores:
            stats["avg_risk_score"] = sum(scores) / len(scores)
    
    return APIResponse(success=True, data=stats)