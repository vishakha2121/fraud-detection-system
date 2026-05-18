"""
Explainability Routes - SHAP explanations for predictions
"""

from fastapi import APIRouter, Depends, HTTPException
from typing import Dict, Any, List, Optional
from datetime import datetime
from sqlalchemy.orm import Session

from ...dependencies import get_db, get_redis
from ...schemas.response_schema import APIResponse
from ...core.shap_explainer import SHAPExplainer
from ...models.transaction import Transaction
from ...utils.logger import setup_logger

router = APIRouter()
logger = setup_logger(__name__)
shap_explainer = SHAPExplainer()

@router.get("/{transaction_id}")
async def get_transaction_explanation(
    transaction_id: str,
    db: Session = Depends(get_db)
):
    """
    Get SHAP explanation for a specific transaction
    """
    # Get transaction from database
    transaction = db.query(Transaction).filter(
        Transaction.transaction_id == transaction_id
    ).first()
    
    if not transaction:
        raise HTTPException(status_code=404, detail="Transaction not found")
    
    # Generate explanation
    explanation = await shap_explainer.explain_transaction(transaction)
    
    return APIResponse(success=True, data=explanation)

@router.post("/explain-features")
async def explain_features(
    features: Dict[str, Any],
    db: Session = Depends(get_db)
):
    """
    Get SHAP explanation for custom feature values
    """
    explanation = await shap_explainer.explain_features(features)
    
    return APIResponse(success=True, data=explanation)

@router.get("/global/{feature_name}")
async def get_feature_contribution(
    feature_name: str,
    db: Session = Depends(get_db)
):
    """
    Get global SHAP contribution for a specific feature
    """
    contribution = shap_explainer.get_feature_contribution(feature_name)
    
    if contribution is None:
        raise HTTPException(status_code=404, detail="Feature not found")
    
    return APIResponse(success=True, data=contribution)

@router.get("/summary/all")
async def get_summary_plot_data():
    """
    Get data for summary plot visualization
    """
    summary_data = shap_explainer.get_summary_data()
    return APIResponse(success=True, data=summary_data)

@router.get("/waterfall/{transaction_id}")
async def get_waterfall_plot(
    transaction_id: str,
    db: Session = Depends(get_db)
):
    """
    Get waterfall plot data for a transaction
    """
    transaction = db.query(Transaction).filter(
        Transaction.transaction_id == transaction_id
    ).first()
    
    if not transaction:
        raise HTTPException(status_code=404, detail="Transaction not found")
    
    waterfall_data = await shap_explainer.get_waterfall_data(transaction)
    return APIResponse(success=True, data=waterfall_data)

@router.get("/force-plot/{transaction_id}")
async def get_force_plot_data(
    transaction_id: str,
    db: Session = Depends(get_db)
):
    """
    Get force plot data for SHAP visualization
    """
    transaction = db.query(Transaction).filter(
        Transaction.transaction_id == transaction_id
    ).first()
    
    if not transaction:
        raise HTTPException(status_code=404, detail="Transaction not found")
    
    force_data = await shap_explainer.get_force_plot_data(transaction)
    return APIResponse(success=True, data=force_data)

@router.get("/dependence/{feature_name}")
async def get_dependence_plot(
    feature_name: str,
    interaction_feature: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """
    Get dependence plot data for feature interactions
    """
    dependence_data = shap_explainer.get_dependence_data(feature_name, interaction_feature)
    return APIResponse(success=True, data=dependence_data)

@router.get("/feature-list")
async def get_explainable_features():
    """
    Get list of features that can be explained
    """
    features = shap_explainer.get_available_features()
    return APIResponse(success=True, data=features)