"""
Model Evaluation - Evaluate model performance metrics
"""

import numpy as np
import pandas as pd
from typing import Dict, Any, List, Tuple, Optional
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score,
    roc_auc_score, roc_curve, confusion_matrix, classification_report,
    precision_recall_curve, average_precision_score
)
from datetime import datetime, timedelta
from sqlalchemy.orm import Session

from ..utils.logger import setup_logger

logger = setup_logger(__name__)

class ModelEvaluator:
    """
    Evaluate fraud detection model performance
    """
    
    def __init__(self):
        self.evaluation_history = []
        
    def calculate_metrics(self, y_true: np.ndarray, y_pred: np.ndarray,
                          y_pred_proba: Optional[np.ndarray] = None) -> Dict[str, float]:
        """
        Calculate comprehensive evaluation metrics
        """
        metrics = {
            'accuracy': float(accuracy_score(y_true, y_pred)),
            'precision': float(precision_score(y_true, y_pred, zero_division=0)),
            'recall': float(recall_score(y_true, y_pred, zero_division=0)),
            'f1_score': float(f1_score(y_true, y_pred, zero_division=0))
        }
        
        # Add ROC-AUC if probabilities available
        if y_pred_proba is not None:
            metrics['roc_auc'] = float(roc_auc_score(y_true, y_pred_proba))
            metrics['average_precision'] = float(average_precision_score(y_true, y_pred_proba))
        
        # Calculate confusion matrix
        tn, fp, fn, tp = confusion_matrix(y_true, y_pred).ravel()
        metrics['confusion_matrix'] = {
            'true_negative': int(tn),
            'false_positive': int(fp),
            'false_negative': int(fn),
            'true_positive': int(tp)
        }
        
        # Additional metrics
        metrics['true_negative_rate'] = tn / (tn + fp) if (tn + fp) > 0 else 0
        metrics['true_positive_rate'] = metrics['recall']
        metrics['false_positive_rate'] = fp / (fp + tn) if (fp + tn) > 0 else 0
        metrics['false_negative_rate'] = fn / (fn + tp) if (fn + tp) > 0 else 0
        
        # Matthews Correlation Coefficient
        numerator = (tp * tn) - (fp * fn)
        denominator = np.sqrt((tp + fp) * (tp + fn) * (tn + fp) * (tn + fn))
        metrics['mcc'] = float(numerator / denominator) if denominator > 0 else 0
        
        return metrics
    
    def get_roc_curve_data(self, y_true: np.ndarray, y_pred_proba: np.ndarray) -> Dict[str, List[float]]:
        """
        Get ROC curve data for visualization
        """
        fpr, tpr, thresholds = roc_curve(y_true, y_pred_proba)
        
        return {
            'fpr': fpr.tolist(),
            'tpr': tpr.tolist(),
            'thresholds': thresholds.tolist(),
            'auc': float(roc_auc_score(y_true, y_pred_proba))
        }
    
    def get_precision_recall_curve_data(self, y_true: np.ndarray, 
                                        y_pred_proba: np.ndarray) -> Dict[str, List[float]]:
        """
        Get Precision-Recall curve data
        """
        precision, recall, thresholds = precision_recall_curve(y_true, y_pred_proba)
        
        return {
            'precision': precision.tolist(),
            'recall': recall.tolist(),
            'thresholds': thresholds.tolist(),
            'average_precision': float(average_precision_score(y_true, y_pred_proba))
        }
    
    def evaluate_at_thresholds(self, y_true: np.ndarray, y_pred_proba: np.ndarray,
                               thresholds: List[float] = [0.3, 0.5, 0.7, 0.8, 0.9]) -> Dict[str, Any]:
        """
        Evaluate model performance at different thresholds
        """
        results = {}
        
        for threshold in thresholds:
            y_pred = (y_pred_proba >= threshold).astype(int)
            metrics = self.calculate_metrics(y_true, y_pred, y_pred_proba)
            results[f'threshold_{threshold}'] = metrics
        
        return results
    
    def get_classification_report(self, y_true: np.ndarray, y_pred: np.ndarray,
                                   target_names: List[str] = None) -> Dict:
        """
        Get detailed classification report
        """
        if target_names is None:
            target_names = ['Legitimate', 'Fraudulent']
        
        report = classification_report(y_true, y_pred, target_names=target_names, output_dict=True)
        
        return report
    
    def calculate_cost_savings(self, y_true: np.ndarray, y_pred: np.ndarray,
                               cost_per_fraud: float = 1000.0,
                               cost_per_review: float = 10.0) -> Dict[str, float]:
        """
        Calculate estimated cost savings from fraud detection
        """
        tn, fp, fn, tp = confusion_matrix(y_true, y_pred).ravel()
        
        # Without model: all frauds go undetected
        cost_without_model = (tp + fn) * cost_per_fraud
        
        # With model: cost of reviewing false positives + cost of missed frauds
        cost_with_model = (fp * cost_per_review) + (fn * cost_per_fraud)
        
        savings = cost_without_model - cost_with_model
        savings_percentage = (savings / cost_without_model) * 100 if cost_without_model > 0 else 0
        
        return {
            'cost_without_model': float(cost_without_model),
            'cost_with_model': float(cost_with_model),
            'total_savings': float(savings),
            'savings_percentage': float(savings_percentage),
            'fraud_caught': tp,
            'fraud_missed': fn,
            'false_alerts': fp
        }
    
    def evaluate_on_transactions(self, db: Session, model, 
                                 days: int = 30) -> Dict[str, Any]:
        """
        Evaluate model on actual transaction data from database
        """
        from ..models.transaction import Transaction
        
        # Query transactions from last N days
        start_date = datetime.now() - timedelta(days=days)
        transactions = db.query(Transaction).filter(
            Transaction.timestamp >= start_date
        ).all()
        
        if not transactions:
            return {'error': 'No transactions found for evaluation'}
        
        # Extract actual vs predicted
        y_true = [1 if t.is_fraud else 0 for t in transactions]
        y_pred = [1 if t.predicted_fraud else 0 for t in transactions]
        y_pred_proba = [t.fraud_probability for t in transactions if t.fraud_probability]
        
        # Calculate metrics
        metrics = self.calculate_metrics(np.array(y_true), np.array(y_pred))
        
        if y_pred_proba:
            metrics['roc_auc'] = roc_auc_score(y_true, y_pred_proba)
        
        return {
            'period_days': days,
            'total_transactions': len(transactions),
            'metrics': metrics,
            'evaluated_at': datetime.now().isoformat()
        }
    
    def compare_models(self, models_predictions: Dict[str, Dict]) -> pd.DataFrame:
        """
        Compare multiple models' performance
        """
        comparison_data = []
        
        for model_name, predictions in models_predictions.items():
            y_true = predictions.get('y_true')
            y_pred = predictions.get('y_pred')
            y_pred_proba = predictions.get('y_pred_proba')
            
            if y_true is not None and y_pred is not None:
                metrics = self.calculate_metrics(y_true, y_pred, y_pred_proba)
                metrics['model_name'] = model_name
                comparison_data.append(metrics)
        
        return pd.DataFrame(comparison_data)
    
    def log_evaluation(self, model_name: str, metrics: Dict[str, Any]):
        """
        Log model evaluation results
        """
        self.evaluation_history.append({
            'timestamp': datetime.now().isoformat(),
            'model_name': model_name,
            'metrics': metrics
        })
        
        # Keep only last 100 evaluations
        if len(self.evaluation_history) > 100:
            self.evaluation_history = self.evaluation_history[-100:]
    
    def get_evaluation_history(self, model_name: Optional[str] = None) -> List[Dict]:
        """
        Get evaluation history
        """
        if model_name:
            return [e for e in self.evaluation_history if e['model_name'] == model_name]
        return self.evaluation_history
    
    def get_metrics_from_db(self, db: Session) -> Dict[str, Any]:
        """
        Get model metrics stored in database
        """
        from ..models.transaction import Transaction
        
        # Get recent predictions
        thirty_days_ago = datetime.now() - timedelta(days=30)
        
        recent = db.query(Transaction).filter(
            Transaction.timestamp >= thirty_days_ago,
            Transaction.predicted_fraud.isnot(None)
        ).all()
        
        if not recent:
            return {
                'status': 'no_data',
                'message': 'No prediction data available'
            }
        
        y_true = [1 if t.is_fraud else 0 for t in recent]
        y_pred = [1 if t.predicted_fraud else 0 for t in recent]
        
        metrics = self.calculate_metrics(np.array(y_true), np.array(y_pred))
        
        return {
            'status': 'success',
            'period': '30_days',
            'total_predictions': len(recent),
            'metrics': metrics,
            'evaluated_at': datetime.now().isoformat()
        }