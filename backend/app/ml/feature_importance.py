"""
Feature Importance Analysis - Analyze and visualize feature importance
"""

import numpy as np
import pandas as pd
from typing import Dict, List, Any, Optional, Tuple
import json
from datetime import datetime

from ..utils.logger import setup_logger

logger = setup_logger(__name__)

class FeatureImportanceAnalyzer:
    """
    Analyze feature importance from trained models
    """
    
    def __init__(self):
        self.feature_importance_scores = {}
        self.feature_correlations = {}
        
    def calculate_importance(self, model, feature_names: List[str], 
                             importance_type: str = 'gain') -> pd.DataFrame:
        """
        Calculate feature importance from trained model
        """
        try:
            # Get feature importance based on model type
            if hasattr(model, 'feature_importances_'):
                importances = model.feature_importances_
            elif hasattr(model, 'coef_'):
                importances = np.abs(model.coef_[0])
            else:
                # Try XGBoost/LightGBM specific methods
                if hasattr(model, 'get_booster'):
                    importances = model.get_booster().get_score(importance_type=importance_type)
                    importances = np.array(list(importances.values()))
                else:
                    importances = np.ones(len(feature_names))
            
            # Create DataFrame
            importance_df = pd.DataFrame({
                'feature': feature_names[:len(importances)],
                'importance': importances,
                'importance_normalized': importances / importances.sum() if importances.sum() > 0 else importances
            }).sort_values('importance', ascending=False)
            
            # Store in cache
            self.feature_importance_scores['current'] = importance_df.to_dict('records')
            
            return importance_df
            
        except Exception as e:
            logger.error(f"Error calculating feature importance: {e}")
            return pd.DataFrame()
    
    def get_top_features(self, model, feature_names: List[str], 
                        top_n: int = 10) -> List[Dict[str, Any]]:
        """
        Get top N most important features
        """
        importance_df = self.calculate_importance(model, feature_names)
        
        if importance_df.empty:
            return []
        
        top_features = importance_df.head(top_n).to_dict('records')
        
        # Add feature descriptions
        for feature in top_features:
            feature['description'] = self._get_feature_description(feature['feature'])
        
        return top_features
    
    def calculate_correlation(self, X: np.ndarray, feature_names: List[str]) -> Dict[str, Any]:
        """
        Calculate feature correlations
        """
        try:
            # Calculate correlation matrix
            corr_matrix = np.corrcoef(X.T)
            
            # Find highly correlated features
            high_corr_pairs = []
            for i in range(len(feature_names)):
                for j in range(i+1, len(feature_names)):
                    corr = abs(corr_matrix[i, j])
                    if corr > 0.8:  # High correlation threshold
                        high_corr_pairs.append({
                            'feature1': feature_names[i],
                            'feature2': feature_names[j],
                            'correlation': float(corr)
                        })
            
            self.feature_correlations = {
                'correlation_matrix': corr_matrix.tolist(),
                'high_correlation_pairs': high_corr_pairs
            }
            
            return self.feature_correlations
            
        except Exception as e:
            logger.error(f"Error calculating correlations: {e}")
            return {}
    
    def get_shap_importance(self, shap_values: np.ndarray, 
                           feature_names: List[str]) -> pd.DataFrame:
        """
        Get SHAP-based feature importance
        """
        try:
            # Calculate mean absolute SHAP values
            mean_abs_shap = np.mean(np.abs(shap_values), axis=0)
            
            importance_df = pd.DataFrame({
                'feature': feature_names[:len(mean_abs_shap)],
                'shap_importance': mean_abs_shap,
                'importance_normalized': mean_abs_shap / mean_abs_shap.sum() if mean_abs_shap.sum() > 0 else mean_abs_shap
            }).sort_values('shap_importance', ascending=False)
            
            return importance_df
            
        except Exception as e:
            logger.error(f"Error calculating SHAP importance: {e}")
            return pd.DataFrame()
    
    def _get_feature_description(self, feature_name: str) -> str:
        """
        Get human-readable description for feature
        """
        descriptions = {
            'amount': 'Transaction amount',
            'amount_log': 'Logarithm of transaction amount',
            'hour': 'Hour of transaction (0-23)',
            'day_of_week': 'Day of week (0=Monday)',
            'is_weekend': 'Whether transaction occurred on weekend',
            'is_night': 'Whether transaction occurred at night (10 PM - 6 AM)',
            'velocity_1h': 'Number of transactions in last hour',
            'velocity_24h': 'Number of transactions in last 24 hours',
            'amount_velocity_1h': 'Total amount in last hour',
            'user_avg_amount': 'User average transaction amount',
            'user_max_amount': 'User maximum transaction amount',
            'amount_to_avg_ratio': 'Amount divided by user average',
            'is_high_risk_location': 'Whether location is high risk',
            'is_high_risk_merchant': 'Whether merchant category is high risk',
            'is_international': 'Whether transaction is international',
            'is_new_device': 'Whether device is new for user',
            'distance_from_home': 'Distance from user home location',
            'payment_crypto': 'Whether payment method is cryptocurrency',
            'tx_type_online': 'Online transaction',
            'tx_type_atm': 'ATM transaction',
            'tx_type_wire_transfer': 'Wire transfer'
        }
        
        return descriptions.get(feature_name, f'Feature: {feature_name}')
    
    def get_feature_groups(self) -> Dict[str, List[str]]:
        """
        Group features by category
        """
        return {
            'transaction': ['amount', 'amount_log', 'transaction_type'],
            'temporal': ['hour', 'minute', 'day_of_week', 'day_of_month', 'month', 'is_weekend', 'is_night'],
            'velocity': ['velocity_1h', 'velocity_6h', 'velocity_24h', 'velocity_7d', 'amount_velocity_1h', 'amount_velocity_24h'],
            'user_history': ['user_total_transactions', 'user_avg_amount', 'user_max_amount', 'user_std_amount', 'amount_to_avg_ratio'],
            'location': ['is_high_risk_location', 'distance_from_home', 'is_international'],
            'device': ['is_new_device', 'has_device'],
            'payment': ['payment_credit_card', 'payment_debit_card', 'payment_paypal', 'payment_crypto'],
            'merchant': ['is_high_risk_merchant']
        }
    
    def generate_importance_report(self, model, feature_names: List[str],
                                  shap_values: Optional[np.ndarray] = None) -> Dict[str, Any]:
        """
        Generate comprehensive feature importance report
        """
        report = {
            'generated_at': datetime.now().isoformat(),
            'total_features': len(feature_names),
            'feature_groups': self.get_feature_groups()
        }
        
        # Get model-based importance
        model_importance = self.get_top_features(model, feature_names, top_n=15)
        report['model_importance'] = model_importance
        
        # Get SHAP importance if provided
        if shap_values is not None:
            shap_importance = self.get_shap_importance(shap_values, feature_names)
            report['shap_importance'] = shap_importance.head(15).to_dict('records')
        
        # Calculate feature groups importance
        group_importance = {}
        groups = self.get_feature_groups()
        
        for group_name, group_features in groups.items():
            group_importance[group_name] = {
                'feature_count': len(group_features),
                'features': group_features
            }
        
        report['group_importance'] = group_importance
        
        return report