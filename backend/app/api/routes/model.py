"""
Model Routes - ML model management and monitoring
"""

from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from typing import Dict, Any, Optional
from datetime import datetime
from sqlalchemy.orm import Session
import joblib
import os

from ...dependencies import get_db, get_redis
from ...schemas.response_schema import APIResponse
from ...services.model_training import ModelTrainingService
from ...ml.model_evaluation import ModelEvaluator
from ...ml.feature_importance import FeatureImportanceAnalyzer
from ...config import settings
from ...utils.logger import setup_logger

router = APIRouter()
logger = setup_logger(__name__)
training_service = ModelTrainingService()
model_evaluator = ModelEvaluator()
feature_analyzer = FeatureImportanceAnalyzer()

@router.get("/info")
async def get_model_info():
    """
    Get current model information
    """
    model_info = {
        "model_name": "XGBoost + LightGBM Ensemble",
        "version": "1.0.0",
        "last_trained": None,
        "model_path": settings.MODEL_PATH,
        "features_used": settings.FEATURE_COLUMNS,
        "fraud_threshold": settings.FRAUD_THRESHOLD
    }
    
    # Check if models exist
    xgb_path = os.path.join(settings.MODEL_PATH, settings.XGBOOST_MODEL_FILE)
    lgb_path = os.path.join(settings.MODEL_PATH, settings.LIGHTGBM_MODEL_FILE)
    
    model_info["xgboost_exists"] = os.path.exists(xgb_path)
    model_info["lightgbm_exists"] = os.path.exists(lgb_path)
    
    # Get last modified time
    if os.path.exists(xgb_path):
        model_info["last_trained"] = datetime.fromtimestamp(
            os.path.getmtime(xgb_path)
        ).isoformat()
    
    return APIResponse(success=True, data=model_info)

@router.post("/retrain")
async def retrain_model(
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """
    Retrain the fraud detection model
    """
    try:
        background_tasks.add_task(training_service.retrain_models, db)
        
        return APIResponse(
            success=True,
            message="Model retraining started in background",
            data={"status": "in_progress", "timestamp": datetime.now().isoformat()}
        )
    except Exception as e:
        logger.error(f"Error starting model retraining: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/metrics")
async def get_model_metrics(
    db: Session = Depends(get_db)
):
    """
    Get model performance metrics
    """
    metrics = model_evaluator.get_metrics(db)
    return APIResponse(success=True, data=metrics)

@router.get("/feature-importance")
async def get_feature_importance(
    top_n: int = 20
):
    """
    Get feature importance scores
    """
    importance_scores = feature_analyzer.get_feature_importance(top_n)
    return APIResponse(success=True, data=importance_scores)

@router.post("/predict-batch")
async def predict_batch(
    features: list,
    db: Session = Depends(get_db)
):
    """
    Batch prediction using current model
    """
    from ...core.fraud_detector import FraudDetector
    detector = FraudDetector()
    
    predictions = []
    for feature_set in features:
        try:
            prediction = detector.predict(feature_set)
            predictions.append(prediction)
        except Exception as e:
            predictions.append({"error": str(e), "features": feature_set})
    
    return APIResponse(
        success=True,
        data={
            "total_predictions": len(predictions),
            "predictions": predictions,
            "timestamp": datetime.now().isoformat()
        }
    )

@router.get("/threshold")
async def get_threshold():
    """
    Get current fraud detection threshold
    """
    return APIResponse(
        success=True,
        data={
            "threshold": settings.FRAUD_THRESHOLD,
            "high_risk": settings.HIGH_RISK_THRESHOLD,
            "medium_risk": settings.MEDIUM_RISK_THRESHOLD,
            "low_risk": settings.LOW_RISK_THRESHOLD
        }
    )

@router.put("/threshold")
async def update_threshold(
    threshold_value: float,
    db: Session = Depends(get_db)
):
    """
    Update fraud detection threshold
    """
    if not 0 <= threshold_value <= 1:
        raise HTTPException(status_code=400, detail="Threshold must be between 0 and 1")
    
    # Update in memory (in practice, save to database)
    settings.FRAUD_THRESHOLD = threshold_value
    
    return APIResponse(
        success=True,
        message=f"Fraud threshold updated to {threshold_value}",
        data={"new_threshold": threshold_value}
    )

@router.get("/confusion-matrix")
async def get_confusion_matrix(
    days: int = 30,
    db: Session = Depends(get_db)
):
    """
    Get confusion matrix for recent predictions
    """
    from datetime import datetime, timedelta
    start_date = datetime.now() - timedelta(days=days)
    
    metrics = model_evaluator.get_confusion_matrix(db, start_date)
    return APIResponse(success=True, data=metrics)

@router.get("/roc-data")
async def get_roc_data(
    db: Session = Depends(get_db)
):
    """
    Get ROC curve data points
    """
    roc_data = model_evaluator.get_roc_curve(db)
    return APIResponse(success=True, data=roc_data)