"""
XGBoost Training Module - Train and save XGBoost model for fraud detection
"""

import numpy as np
import pandas as pd
import joblib
import xgboost as xgb
from typing import Dict, Any, Tuple, Optional
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import classification_report, confusion_matrix, roc_auc_score
from datetime import datetime
import os
from pathlib import Path

from ..config import settings
from ..utils.logger import setup_logger

logger = setup_logger(__name__)

class XGBoostTrainer:
    """
    Trainer for XGBoost fraud detection model
    """
    
    def __init__(self):
        self.model = None
        self.scaler = None
        self.feature_importance = None
        self.training_history = []
        
    def generate_synthetic_data(self, n_samples: int = 10000, fraud_ratio: float = 0.05) -> Tuple[np.ndarray, np.ndarray]:
        """
        Generate synthetic transaction data for training
        """
        np.random.seed(42)
        
        n_features = 25
        n_fraud = int(n_samples * fraud_ratio)
        n_normal = n_samples - n_fraud
        
        # Normal transactions
        X_normal = np.random.randn(n_normal, n_features)
        X_normal[:, 0] = np.abs(X_normal[:, 0]) * 100  # Amount feature
        X_normal[:, 1] = np.random.randint(0, 4, n_normal)  # Transaction type
        X_normal[:, 2] = np.random.randint(0, 24, n_normal)  # Hour
        
        # Fraudulent transactions
        X_fraud = np.random.randn(n_fraud, n_features) * 1.5
        X_fraud[:, 0] = np.abs(X_fraud[:, 0]) * 500 + 1000  # Higher amounts
        X_fraud[:, 1] = np.random.randint(0, 4, n_fraud)
        X_fraud[:, 2] = np.random.choice([0, 1, 2, 3, 22, 23], n_fraud)  # Unusual hours
        
        # Add some specific fraud patterns
        X_fraud[:int(n_fraud*0.3), 5] = 1  # High risk location
        X_fraud[:int(n_fraud*0.2), 8] = 5  # High velocity
        X_fraud[:int(n_fraud*0.15), 10] = 1  # New device
        
        # Combine
        X = np.vstack([X_normal, X_fraud])
        y = np.hstack([np.zeros(n_normal), np.ones(n_fraud)])
        
        # Shuffle
        indices = np.random.permutation(len(X))
        X = X[indices]
        y = y[indices]
        
        logger.info(f"Generated {n_samples} samples ({n_fraud} fraudulent, {n_normal} normal)")
        return X, y
    
    def preprocess_data(self, X: np.ndarray, fit_scaler: bool = True) -> np.ndarray:
        """
        Preprocess and scale features
        """
        if fit_scaler:
            self.scaler = StandardScaler()
            X_scaled = self.scaler.fit_transform(X)
        else:
            X_scaled = self.scaler.transform(X) if self.scaler else X
        
        return X_scaled
    
    def train(self, X_train: np.ndarray, y_train: np.ndarray, 
              X_val: np.ndarray = None, y_val: np.ndarray = None) -> Dict[str, Any]:
        """
        Train XGBoost model
        """
        logger.info("Starting XGBoost training...")
        
        # Define model parameters
        params = {
            'n_estimators': 150,
            'max_depth': 7,
            'learning_rate': 0.1,
            'subsample': 0.8,
            'colsample_bytree': 0.8,
            'min_child_weight': 3,
            'gamma': 0.1,
            'reg_alpha': 0.1,
            'reg_lambda': 1,
            'scale_pos_weight': len(y_train[y_train==0]) / len(y_train[y_train==1]),
            'random_state': 42,
            'n_jobs': -1,
            'eval_metric': 'auc',
            'early_stopping_rounds': 20
        }
        
        # Create model
        self.model = xgb.XGBClassifier(**params)
        
        # Prepare evaluation set
        eval_set = [(X_train, y_train)]
        if X_val is not None and y_val is not None:
            eval_set.append((X_val, y_val))
        
        # Train model
        self.model.fit(
            X_train, y_train,
            eval_set=eval_set,
            verbose=False
        )
        
        # Calculate feature importance
        self.feature_importance = self.model.feature_importances_
        
        # Evaluate on validation set if provided
        metrics = {}
        if X_val is not None and y_val is not None:
            y_pred = self.model.predict(X_val)
            y_pred_proba = self.model.predict_proba(X_val)[:, 1]
            
            metrics = {
                'accuracy': float(np.mean(y_pred == y_val)),
                'roc_auc': float(roc_auc_score(y_val, y_pred_proba)),
                'predictions': y_pred.tolist(),
                'probabilities': y_pred_proba.tolist()
            }
            
            logger.info(f"Validation Accuracy: {metrics['accuracy']:.4f}")
            logger.info(f"Validation ROC-AUC: {metrics['roc_auc']:.4f}")
        
        # Record training history
        self.training_history.append({
            'timestamp': datetime.now().isoformat(),
            'metrics': metrics,
            'n_estimators': params['n_estimators'],
            'max_depth': params['max_depth']
        })
        
        logger.info("XGBoost training completed")
        return metrics
    
    def cross_validate(self, X: np.ndarray, y: np.ndarray, cv: int = 5) -> Dict[str, float]:
        """
        Perform cross-validation
        """
        logger.info(f"Performing {cv}-fold cross-validation...")
        
        # Define base model
        model = xgb.XGBClassifier(
            n_estimators=100,
            max_depth=6,
            learning_rate=0.1,
            random_state=42,
            n_jobs=-1
        )
        
        # Perform cross-validation
        scores = cross_val_score(model, X, y, cv=cv, scoring='roc_auc')
        
        results = {
            'mean_auc': float(scores.mean()),
            'std_auc': float(scores.std()),
            'scores': scores.tolist()
        }
        
        logger.info(f"Cross-validation ROC-AUC: {results['mean_auc']:.4f} (+/- {results['std_auc']:.4f})")
        return results
    
    def save_model(self, filepath: Optional[str] = None) -> str:
        """
        Save trained model to disk
        """
        if filepath is None:
            filepath = Path(settings.MODEL_PATH) / settings.XGBOOST_MODEL_FILE
        
        # Create directory if not exists
        Path(filepath).parent.mkdir(parents=True, exist_ok=True)
        
        # Save model
        joblib.dump(self.model, filepath)
        logger.info(f"XGBoost model saved to {filepath}")
        
        # Save scaler
        if self.scaler:
            scaler_path = Path(settings.MODEL_PATH) / settings.SCALER_FILE
            joblib.dump(self.scaler, scaler_path)
            logger.info(f"Scaler saved to {scaler_path}")
        
        return str(filepath)
    
    def load_model(self, filepath: Optional[str] = None) -> bool:
        """
        Load trained model from disk
        """
        if filepath is None:
            filepath = Path(settings.MODEL_PATH) / settings.XGBOOST_MODEL_FILE
        
        try:
            self.model = joblib.load(filepath)
            logger.info(f"XGBoost model loaded from {filepath}")
            
            # Load scaler
            scaler_path = Path(settings.MODEL_PATH) / settings.SCALER_FILE
            if scaler_path.exists():
                self.scaler = joblib.load(scaler_path)
                logger.info("Scaler loaded")
            
            return True
        except Exception as e:
            logger.error(f"Error loading model: {e}")
            return False
    
    def predict(self, X: np.ndarray) -> np.ndarray:
        """
        Make predictions
        """
        if self.model is None:
            raise ValueError("Model not trained. Call train() or load_model() first.")
        
        if self.scaler:
            X = self.scaler.transform(X)
        
        return self.model.predict(X)
    
    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        """
        Get prediction probabilities
        """
        if self.model is None:
            raise ValueError("Model not trained. Call train() or load_model() first.")
        
        if self.scaler:
            X = self.scaler.transform(X)
        
        return self.model.predict_proba(X)
    
    def get_feature_importance(self, feature_names: Optional[list] = None) -> pd.DataFrame:
        """
        Get feature importance as DataFrame
        """
        if self.feature_importance is None:
            return pd.DataFrame()
        
        if feature_names is None:
            feature_names = [f"feature_{i}" for i in range(len(self.feature_importance))]
        
        importance_df = pd.DataFrame({
            'feature': feature_names,
            'importance': self.feature_importance
        }).sort_values('importance', ascending=False)
        
        return importance_df
    
    def get_model_info(self) -> Dict[str, Any]:
        """
        Get model information
        """
        return {
            'model_type': 'XGBoost',
            'is_trained': self.model is not None,
            'feature_importance': self.feature_importance.tolist() if self.feature_importance is not None else None,
            'training_history': self.training_history,
            'model_params': self.model.get_params() if self.model else None
        }


# Convenience function for quick training
def train_xgboost_model(save: bool = True) -> XGBoostTrainer:
    """
    Quick function to train XGBoost model
    """
    trainer = XGBoostTrainer()
    
    # Generate data
    X, y = trainer.generate_synthetic_data(n_samples=15000)
    
    # Split data
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    
    # Preprocess
    X_train_scaled = trainer.preprocess_data(X_train, fit_scaler=True)
    X_test_scaled = trainer.preprocess_data(X_test, fit_scaler=False)
    
    # Train
    metrics = trainer.train(X_train_scaled, y_train, X_test_scaled, y_test)
    
    # Cross-validate
    cv_results = trainer.cross_validate(X_train_scaled, y_train)
    
    # Save model
    if save:
        trainer.save_model()
    
    logger.info(f"XGBoost training complete. Test AUC: {metrics.get('roc_auc', 0):.4f}")
    return trainer