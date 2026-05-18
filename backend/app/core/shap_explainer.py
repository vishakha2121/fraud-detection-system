"""
SHAP Explainer - Model explainability using SHAP values
"""

import numpy as np
import pandas as pd
from typing import Dict, Any, List, Optional
import json
import shap
import joblib
from pathlib import Path

from ..config import settings
from ..utils.logger import setup_logger

logger = setup_logger(__name__)

class SHAPExplainer:
    """
    Generate SHAP explanations for fraud predictions
    """
    
    def __init__(self):
        self.explainer = None
        self.model = None
        self.feature_names = settings.FEATURE_COLUMNS
        self.background_data = None
        self.initialize_explainer()
    
    def initialize_explainer(self):
        """
        Initialize SHAP explainer with loaded model
        """
        try:
            # Load model
            model_path = Path(settings.MODEL_PATH) / settings.XGBOOST_MODEL_FILE
            if model_path.exists():
                self.model = joblib.load(model_path)
                
                # Create background dataset (simplified for practice)
                self.background_data = np.random.randn(100, len(self.feature_names))
                
                # Create SHAP explainer
                self.explainer = shap.TreeExplainer(self.model)
                logger.info("SHAP explainer initialized successfully")
            else:
                logger.warning("Model not found for SHAP explainer")
        except Exception as e:
            logger.error(f"Error initializing SHAP explainer: {e}")
    
    async def explain_transaction(self, transaction) -> Dict[str, Any]:
        """
        Generate SHAP explanation for a transaction
        """
        try:
            # Convert transaction to feature vector
            features = self._transaction_to_features(transaction)
            
            # Calculate SHAP values
            shap_values = self.explainer.shap_values(features)
            
            # Format explanation
            explanation = self._format_shap_explanation(features, shap_values)
            
            return explanation
            
        except Exception as e:
            logger.error(f"Error generating SHAP explanation: {e}")
            return self._fallback_explanation(transaction)
    
    async def explain_features(self, features: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate SHAP explanation for custom features
        """
        try:
            # Convert dict to feature array
            feature_array = self._dict_to_features(features)
            
            # Calculate SHAP values
            shap_values = self.explainer.shap_values(feature_array)
            
            # Format explanation
            explanation = self._format_shap_explanation(feature_array, shap_values)
            
            return explanation
            
        except Exception as e:
            logger.error(f"Error explaining features: {e}")
            return {"error": str(e), "fallback": True}
    
    def _transaction_to_features(self, transaction) -> np.ndarray:
        """
        Convert transaction object to feature array
        """
        # Extract features from transaction
        features = []
        
        # Amount
        features.append(float(transaction.amount) if transaction.amount else 0)
        
        # Transaction type (one-hot encoded simplified)
        tx_type = transaction.transaction_type if hasattr(transaction, 'transaction_type') else 'unknown'
        tx_types = ['online', 'in_store', 'atm', 'wire_transfer']
        for t in tx_types:
            features.append(1 if tx_type == t else 0)
        
        # Time features
        if hasattr(transaction, 'timestamp') and transaction.timestamp:
            hour = transaction.timestamp.hour
            day = transaction.timestamp.weekday()
        else:
            hour, day = 12, 3
        
        features.extend([hour, day, 1 if hour < 6 or hour > 22 else 0])
        
        # Location risk
        location = transaction.location if hasattr(transaction, 'location') else ''
        high_risk = ['Nigeria', 'Russia', 'North Korea']
        features.append(1 if any(r in location for r in high_risk) else 0)
        
        # Device and IP features
        features.append(1 if hasattr(transaction, 'device_id') and len(transaction.device_id or '') < 10 else 0)
        
        # Velocity features
        features.append(getattr(transaction, 'velocity_1h', 0))
        features.append(getattr(transaction, 'velocity_24h', 0))
        
        # History features
        features.append(getattr(transaction, 'avg_transaction_amount_7d', features[0]))
        features.append(getattr(transaction, 'transaction_count_24h', 1))
        
        # Payment method
        payment = getattr(transaction, 'payment_method', 'credit_card')
        payment_map = {'credit_card': 0, 'debit_card': 1, 'paypal': 2, 'crypto': 3}
        features.append(payment_map.get(payment, 0))
        
        # Merchant category
        merchant = getattr(transaction, 'merchant_category', 'general')
        high_risk_merchants = ['gambling', 'adult', 'crypto']
        features.append(1 if merchant in high_risk_merchants else 0)
        
        # Pad to match expected feature count
        while len(features) < len(self.feature_names):
            features.append(0)
        
        return np.array(features).reshape(1, -1)
    
    def _dict_to_features(self, features_dict: Dict[str, Any]) -> np.ndarray:
        """
        Convert dictionary to feature array
        """
        features = []
        for feature_name in self.feature_names:
            value = features_dict.get(feature_name, 0)
            features.append(float(value))
        
        return np.array(features).reshape(1, -1)
    
    def _format_shap_explanation(self, features: np.ndarray, shap_values: np.ndarray) -> Dict[str, Any]:
        """
        Format SHAP values into readable explanation
        """
        # Get top contributing features
        shap_vals = shap_values[0] if len(shap_values.shape) > 1 else shap_values
        
        # Create feature contributions
        contributions = []
        for i, (feature, shap_val) in enumerate(zip(self.feature_names[:len(shap_vals)], shap_vals)):
            contributions.append({
                'feature': feature,
                'shap_value': float(shap_val),
                'impact': 'increases risk' if shap_val > 0 else 'decreases risk',
                'magnitude': abs(float(shap_val))
            })
        
        # Sort by magnitude
        contributions.sort(key=lambda x: x['magnitude'], reverse=True)
        
        # Calculate base value (expected output)
        base_value = float(np.mean(shap_values)) if hasattr(shap_values, 'mean') else 0.5
        
        # Calculate final prediction
        prediction = base_value + np.sum(shap_vals)
        
        return {
            'base_value': base_value,
            'prediction': float(prediction),
            'top_contributors': contributions[:10],  # Top 10 features
            'all_contributors': contributions,
            'summary': self._generate_summary(contributions[:5])
        }
    
    def _generate_summary(self, top_contributors: List[Dict]) -> str:
        """
        Generate human-readable summary of explanation
        """
        risk_increasing = [c for c in top_contributors if c['impact'] == 'increases risk']
        risk_decreasing = [c for c in top_contributors if c['impact'] == 'decreases risk']
        
        summary_parts = []
        
        if risk_increasing:
            features = ', '.join([c['feature'] for c in risk_increasing[:3]])
            summary_parts.append(f"Risk increased due to: {features}")
        
        if risk_decreasing:
            features = ', '.join([c['feature'] for c in risk_decreasing[:3]])
            summary_parts.append(f"Risk decreased due to: {features}")
        
        return '. '.join(summary_parts) if summary_parts else "No significant risk factors identified"
    
    def _fallback_explanation(self, transaction) -> Dict[str, Any]:
        """
        Generate fallback explanation when SHAP is unavailable
        """
        # Rule-based explanation
        risk_factors = []
        
        if hasattr(transaction, 'amount') and transaction.amount > 5000:
            risk_factors.append({
                'feature': 'amount',
                'impact': 'increases risk',
                'reason': f"High transaction amount: ${transaction.amount:,.2f}"
            })
        
        if hasattr(transaction, 'location') and transaction.location:
            high_risk = ['Nigeria', 'Russia', 'North Korea']
            if any(r in transaction.location for r in high_risk):
                risk_factors.append({
                    'feature': 'location',
                    'impact': 'increases risk',
                    'reason': f"Transaction from high-risk location: {transaction.location}"
                })
        
        return {
            'base_value': 0.5,
            'prediction': getattr(transaction, 'risk_score', 0.5),
            'top_contributors': risk_factors,
            'all_contributors': risk_factors,
            'summary': f"Found {len(risk_factors)} risk factors",
            'fallback': True
        }
    
    def get_feature_contribution(self, feature_name: str) -> Optional[Dict]:
        """
        Get global SHAP contribution for a specific feature
        """
        if feature_name not in self.feature_names:
            return None
        
        # This would normally compute from full dataset
        # Return sample data for practice
        return {
            'feature': feature_name,
            'mean_absolute_shap': 0.15,
            'direction': 'positive' if feature_name in ['amount', 'velocity'] else 'negative',
            'importance_rank': self.feature_names.index(feature_name) + 1
        }
    
    def get_summary_data(self) -> Dict[str, Any]:
        """
        Get data for summary plot visualization
        """
        # Return sample data for practice
        features = self.feature_names[:10]
        importance_values = np.random.rand(len(features))
        
        return {
            'features': features,
            'importance_values': importance_values.tolist(),
            'max_importance': float(max(importance_values)),
            'min_importance': float(min(importance_values))
        }
    
    async def get_waterfall_data(self, transaction) -> Dict[str, Any]:
        """
        Get waterfall plot data for a transaction
        """
        explanation = await self.explain_transaction(transaction)
        
        # Format for waterfall chart
        waterfall_data = []
        current_value = explanation['base_value']
        
        for contributor in explanation['top_contributors'][:5]:
            waterfall_data.append({
                'label': contributor['feature'],
                'start': current_value,
                'end': current_value + contributor['shap_value'],
                'delta': contributor['shap_value'],
                'impact': contributor['impact']
            })
            current_value += contributor['shap_value']
        
        return {
            'base_value': explanation['base_value'],
            'final_value': explanation['prediction'],
            'steps': waterfall_data
        }
    
    async def get_force_plot_data(self, transaction) -> Dict[str, Any]:
        """
        Get force plot data for SHAP visualization
        """
        explanation = await self.explain_transaction(transaction)
        
        return {
            'base_value': explanation['base_value'],
            'output_value': explanation['prediction'],
            'features': [
                {
                    'name': c['feature'],
                    'value': c['shap_value'],
                    'effect': 'positive' if c['shap_value'] > 0 else 'negative'
                }
                for c in explanation['top_contributors'][:8]
            ]
        }
    
    def get_dependence_data(self, feature_name: str, interaction_feature: Optional[str] = None) -> Dict:
        """
        Get dependence plot data for feature interactions
        """
        # Return sample data for practice
        x_values = np.random.randn(100)
        y_values = np.random.randn(100)
        
        return {
            'feature': feature_name,
            'interaction_feature': interaction_feature,
            'x': x_values.tolist(),
            'y': y_values.tolist(),
            'correlation': float(np.corrcoef(x_values, y_values)[0, 1])
        }
    
    def get_available_features(self) -> List[str]:
        """
        Get list of features that can be explained
        """
        return self.feature_names