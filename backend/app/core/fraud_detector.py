"""
Fraud Detector Core - Main fraud detection logic using XGBoost/LightGBM
"""

import joblib
import numpy as np
import pandas as pd
from typing import Dict, Any, Tuple, Optional
from datetime import datetime
import os
from pathlib import Path

from ..config import settings
from ..utils.logger import setup_logger

logger = setup_logger(__name__)

class FraudDetector:
    """
    Main fraud detection class using ensemble of XGBoost and LightGBM
    """
    
    def __init__(self):
        self.xgboost_model = None
        self.lightgbm_model = None
        self.scaler = None
        self.is_loaded = False
        self.load_models()
    
    def load_models(self):
        """
        Load pre-trained XGBoost and LightGBM models
        """
        try:
            # Load XGBoost model
            xgb_path = Path(settings.MODEL_PATH) / settings.XGBOOST_MODEL_FILE
            if xgb_path.exists():
                self.xgboost_model = joblib.load(xgb_path)
                logger.info("XGBoost model loaded successfully")
            else:
                logger.warning(f"XGBoost model not found at {xgb_path}")
            
            # Load LightGBM model
            lgb_path = Path(settings.MODEL_PATH) / settings.LIGHTGBM_MODEL_FILE
            if lgb_path.exists():
                self.lightgbm_model = joblib.load(lgb_path)
                logger.info("LightGBM model loaded successfully")
            else:
                logger.warning(f"LightGBM model not found at {lgb_path}")
            
            # Load scaler
            scaler_path = Path(settings.MODEL_PATH) / settings.SCALER_FILE
            if scaler_path.exists():
                self.scaler = joblib.load(scaler_path)
                logger.info("Scaler loaded successfully")
            
            self.is_loaded = self.xgboost_model is not None or self.lightgbm_model is not None
            
        except Exception as e:
            logger.error(f"Error loading models: {e}")
            self.is_loaded = False
    
    def preprocess_features(self, transaction_data: Dict[str, Any]) -> np.ndarray:
        """
        Preprocess transaction data into feature vector
        """
        # Extract features from transaction
        features = []
        
        # Numerical features
        amount = float(transaction_data.get('amount', 0))
        features.append(amount)
        features.append(np.log1p(amount))  # Log transform
        
        # Transaction type encoding
        tx_type = transaction_data.get('transaction_type', 'unknown')
        tx_type_map = {
            'online': 0, 'in_store': 1, 'atm': 2, 
            'wire_transfer': 3, 'unknown': 4
        }
        features.append(tx_type_map.get(tx_type, 4))
        
        # Time features
        timestamp = transaction_data.get('timestamp', datetime.now())
        if isinstance(timestamp, str):
            timestamp = datetime.fromisoformat(timestamp)
        
        hour = timestamp.hour
        day_of_week = timestamp.weekday()
        is_weekend = 1 if day_of_week >= 5 else 0
        is_night = 1 if hour < 6 or hour > 22 else 0
        
        features.extend([hour, day_of_week, is_weekend, is_night])
        
        # Location risk (simplified)
        location = transaction_data.get('location', '')
        high_risk_locations = ['Nigeria', 'Russia', 'North Korea', 'Syria']
        is_high_risk_location = 1 if any(risk in location for risk in high_risk_locations) else 0
        features.append(is_high_risk_location)
        
        # Device and IP features
        device_id = transaction_data.get('device_id', '')
        ip_address = transaction_data.get('ip_address', '')
        
        is_new_device = 1 if device_id and len(device_id) < 10 else 0
        is_suspicious_ip = 1 if ip_address and ip_address.startswith('10.') else 0
        
        features.extend([is_new_device, is_suspicious_ip])
        
        # Velocity features (would come from database in real scenario)
        velocity_1h = transaction_data.get('velocity_1h', 0)
        velocity_24h = transaction_data.get('velocity_24h', 0)
        features.extend([velocity_1h, velocity_24h])
        
        # Transaction history features
        avg_amount_7d = transaction_data.get('avg_transaction_amount_7d', amount)
        tx_count_24h = transaction_data.get('transaction_count_24h', 1)
        
        features.append(avg_amount_7d / (amount + 1))  # Ratio to average
        features.append(tx_count_24h)
        
        # Payment method
        payment_method = transaction_data.get('payment_method', 'credit_card')
        payment_map = {'credit_card': 0, 'debit_card': 1, 'paypal': 2, 'crypto': 3}
        features.append(payment_map.get(payment_method, 0))
        
        # Merchant category risk
        merchant = transaction_data.get('merchant_category', 'general')
        high_risk_merchants = ['gambling', 'adult', 'crypto', 'darknet']
        is_high_risk_merchant = 1 if merchant in high_risk_merchants else 0
        features.append(is_high_risk_merchant)
        
        # Convert to numpy array
        feature_array = np.array(features).reshape(1, -1)
        
        # Scale if scaler is available
        if self.scaler:
            feature_array = self.scaler.transform(feature_array)
        
        return feature_array
    
    def predict(self, transaction_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Predict fraud probability for a transaction
        """
        try:
            # Preprocess features
            features = self.preprocess_features(transaction_data)
            
            # Get predictions from both models
            predictions = []
            
            if self.xgboost_model:
                xgb_pred = self.xgboost_model.predict_proba(features)[0][1]
                predictions.append(xgb_pred)
                logger.debug(f"XGBoost prediction: {xgb_pred}")
            
            if self.lightgbm_model:
                lgb_pred = self.lightgbm_model.predict_proba(features)[0][1]
                predictions.append(lgb_pred)
                logger.debug(f"LightGBM prediction: {lgb_pred}")
            
            # Ensemble average if both models exist
            if predictions:
                fraud_probability = np.mean(predictions)
            else:
                # Fallback rule-based detection
                fraud_probability = self.rule_based_detection(transaction_data)
            
            # Determine risk level
            risk_score = fraud_probability
            is_fraud = risk_score >= settings.FRAUD_THRESHOLD
            
            if risk_score >= settings.HIGH_RISK_THRESHOLD:
                risk_level = "high"
            elif risk_score >= settings.MEDIUM_RISK_THRESHOLD:
                risk_level = "medium"
            elif risk_score >= settings.LOW_RISK_THRESHOLD:
                risk_level = "low"
            else:
                risk_level = "minimal"
            
            return {
                "fraud_probability": float(fraud_probability),
                "risk_score": float(risk_score),
                "is_fraud": bool(is_fraud),
                "risk_level": risk_level,
                "model_used": "ensemble" if len(predictions) > 1 else ("xgboost" if self.xgboost_model else "lightgbm"),
                "individual_predictions": {
                    "xgboost": float(predictions[0]) if len(predictions) > 0 else None,
                    "lightgbm": float(predictions[1]) if len(predictions) > 1 else None
                }
            }
            
        except Exception as e:
            logger.error(f"Prediction error: {e}")
            return {
                "fraud_probability": 0.5,
                "risk_score": 0.5,
                "is_fraud": False,
                "risk_level": "unknown",
                "model_used": "fallback",
                "error": str(e)
            }
    
    def rule_based_detection(self, transaction_data: Dict[str, Any]) -> float:
        """
        Fallback rule-based fraud detection when ML models are not available
        """
        risk_score = 0.0
        
        # Amount check
        amount = float(transaction_data.get('amount', 0))
        if amount > 10000:
            risk_score += 0.3
        elif amount > 5000:
            risk_score += 0.2
        elif amount > 1000:
            risk_score += 0.1
        
        # High-risk locations
        location = transaction_data.get('location', '')
        high_risk = ['Nigeria', 'Russia', 'North Korea', 'Syria', 'Iran']
        if any(risk in location for risk in high_risk):
            risk_score += 0.4
        
        # Suspicious hours
        timestamp = transaction_data.get('timestamp', datetime.now())
        if isinstance(timestamp, str):
            timestamp = datetime.fromisoformat(timestamp)
        hour = timestamp.hour
        if hour < 4 or hour > 23:
            risk_score += 0.2
        
        # Large transaction in short time
        velocity = transaction_data.get('velocity_1h', 0)
        if velocity > 5:
            risk_score += 0.3
        
        # New device
        if transaction_data.get('is_new_device', False):
            risk_score += 0.2
        
        return min(risk_score, 1.0)
    
    def predict_batch(self, transactions: list) -> list:
        """
        Predict fraud for multiple transactions
        """
        results = []
        for transaction in transactions:
            result = self.predict(transaction)
            results.append(result)
        return results
    
    def get_model_info(self) -> Dict[str, Any]:
        """
        Get information about loaded models
        """
        return {
            "xgboost_loaded": self.xgboost_model is not None,
            "lightgbm_loaded": self.lightgbm_model is not None,
            "scaler_loaded": self.scaler is not None,
            "models_ready": self.is_loaded,
            "feature_count": 18,  # Number of features we extract
            "threshold": settings.FRAUD_THRESHOLD
        }