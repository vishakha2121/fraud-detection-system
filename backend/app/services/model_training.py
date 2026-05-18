"""
Model Training Service - Train XGBoost and LightGBM models
"""

import numpy as np
import pandas as pd
import joblib
from typing import Dict, Any, Tuple, Optional
from datetime import datetime
import os
from pathlib import Path

try:
    import xgboost as xgb
    XGB_AVAILABLE = True
except ImportError:
    XGB_AVAILABLE = False
    print("XGBoost not available")

try:
    import lightgbm as lgb
    LGB_AVAILABLE = True
except ImportError:
    LGB_AVAILABLE = False
    print("LightGBM not available")

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, roc_auc_score

from ..config import settings
from ..utils.logger import setup_logger

logger = setup_logger(__name__)

class ModelTrainingService:
    """
    Service for training fraud detection models
    """
    
    def __init__(self):
        self.xgb_model = None
        self.lgb_model = None
        self.scaler = None
        self.is_trained = False
    
    async def retrain_models(self, db_session=None) -> Dict[str, Any]:
        """
        Retrain both XGBoost and LightGBM models
        """
        logger.info("Starting model retraining...")
        
        try:
            # Generate synthetic training data (for practice)
            X_train, X_test, y_train, y_test = self._generate_training_data()
            
            # Train scaler
            self.scaler = StandardScaler()
            X_train_scaled = self.scaler.fit_transform(X_train)
            X_test_scaled = self.scaler.transform(X_test)
            
            results = {}
            
            # Train XGBoost
            if XGB_AVAILABLE:
                xgb_results = await self._train_xgboost(X_train_scaled, y_train, X_test_scaled, y_test)
                results['xgboost'] = xgb_results
            else:
                results['xgboost'] = {'error': 'XGBoost not available'}
            
            # Train LightGBM
            if LGB_AVAILABLE:
                lgb_results = await self._train_lightgbm(X_train_scaled, y_train, X_test_scaled, y_test)
                results['lightgbm'] = lgb_results
            else:
                results['lightgbm'] = {'error': 'LightGBM not available'}
            
            # Save models
            self._save_models()
            
            self.is_trained = True
            
            return {
                'success': True,
                'timestamp': datetime.now().isoformat(),
                'results': results
            }
            
        except Exception as e:
            logger.error(f"Model training failed: {e}")
            return {
                'success': False,
                'error': str(e),
                'timestamp': datetime.now().isoformat()
            }
    
    async def _train_xgboost(self, X_train, y_train, X_test, y_test) -> Dict:
        """
        Train XGBoost model
        """
        logger.info("Training XGBoost model...")
        
        # Create XGBoost model
        model = xgb.XGBClassifier(
            n_estimators=100,
            max_depth=6,
            learning_rate=0.1,
            subsample=0.8,
            colsample_bytree=0.8,
            random_state=42,
            use_label_encoder=False,
            eval_metric='logloss'
        )
        
        # Train model
        model.fit(X_train, y_train)
        
        # Make predictions
        y_pred = model.predict(X_test)
        y_pred_proba = model.predict_proba(X_test)[:, 1]
        
        # Calculate metrics
        metrics = {
            'accuracy': float(accuracy_score(y_test, y_pred)),
            'precision': float(precision_score(y_test, y_pred)),
            'recall': float(recall_score(y_test, y_pred)),
            'f1_score': float(f1_score(y_test, y_pred)),
            'roc_auc': float(roc_auc_score(y_test, y_pred_proba))
        }
        
        self.xgb_model = model
        logger.info(f"XGBoost training complete: {metrics}")
        
        return metrics
    
    async def _train_lightgbm(self, X_train, y_train, X_test, y_test) -> Dict:
        """
        Train LightGBM model
        """
        logger.info("Training LightGBM model...")
        
        # Create LightGBM model
        model = lgb.LGBMClassifier(
            n_estimators=100,
            max_depth=6,
            learning_rate=0.1,
            subsample=0.8,
            colsample_bytree=0.8,
            random_state=42,
            verbose=-1
        )
        
        # Train model
        model.fit(X_train, y_train)
        
        # Make predictions
        y_pred = model.predict(X_test)
        y_pred_proba = model.predict_proba(X_test)[:, 1]
        
        # Calculate metrics
        metrics = {
            'accuracy': float(accuracy_score(y_test, y_pred)),
            'precision': float(precision_score(y_test, y_pred)),
            'recall': float(recall_score(y_test, y_pred)),
            'f1_score': float(f1_score(y_test, y_pred)),
            'roc_auc': float(roc_auc_score(y_test, y_pred_proba))
        }
        
        self.lgb_model = model
        logger.info(f"LightGBM training complete: {metrics}")
        
        return metrics
    
    def _generate_training_data(self, n_samples: int = 10000) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
        """
        Generate synthetic training data for practice
        """
        np.random.seed(42)
        
        # Generate features
        n_features = 20
        
        # Normal transactions
        X_normal = np.random.randn(int(n_samples * 0.95), n_features)
        y_normal = np.zeros(int(n_samples * 0.95))
        
        # Fraudulent transactions (with different distribution)
        X_fraud = np.random.randn(int(n_samples * 0.05), n_features) * 1.5 + 1
        y_fraud = np.ones(int(n_samples * 0.05))
        
        # Combine
        X = np.vstack([X_normal, X_fraud])
        y = np.hstack([y_normal, y_fraud])
        
        # Shuffle
        indices = np.random.permutation(len(X))
        X = X[indices]
        y = y[indices]
        
        # Split
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42, stratify=y
        )
        
        return X_train, X_test, y_train, y_test
    
    def _save_models(self):
        """
        Save trained models to disk
        """
        model_path = Path(settings.MODEL_PATH)
        model_path.mkdir(parents=True, exist_ok=True)
        
        # Save XGBoost model
        if self.xgb_model:
            xgb_path = model_path / settings.XGBOOST_MODEL_FILE
            joblib.dump(self.xgb_model, xgb_path)
            logger.info(f"XGBoost model saved to {xgb_path}")
        
        # Save LightGBM model
        if self.lgb_model:
            lgb_path = model_path / settings.LIGHTGBM_MODEL_FILE
            joblib.dump(self.lgb_model, lgb_path)
            logger.info(f"LightGBM model saved to {lgb_path}")
        
        # Save scaler
        if self.scaler:
            scaler_path = model_path / settings.SCALER_FILE
            joblib.dump(self.scaler, scaler_path)
            logger.info(f"Scaler saved to {scaler_path}")
    
    def load_models(self) -> Tuple[Optional[Any], Optional[Any], Optional[Any]]:
        """
        Load saved models from disk
        """
        model_path = Path(settings.MODEL_PATH)
        
        # Load XGBoost
        xgb_path = model_path / settings.XGBOOST_MODEL_FILE
        xgb_model = joblib.load(xgb_path) if xgb_path.exists() else None
        
        # Load LightGBM
        lgb_path = model_path / settings.LIGHTGBM_MODEL_FILE
        lgb_model = joblib.load(lgb_path) if lgb_path.exists() else None
        
        # Load scaler
        scaler_path = model_path / settings.SCALER_FILE
        scaler = joblib.load(scaler_path) if scaler_path.exists() else None
        
        return xgb_model, lgb_model, scaler


# Global training service
training_service = ModelTrainingService()