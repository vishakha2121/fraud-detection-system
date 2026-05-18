"""
Feature Engineering Service - Extract and transform features for ML models
"""

import numpy as np
import pandas as pd
from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
from collections import deque

from ..utils.logger import setup_logger

logger = setup_logger(__name__)

class FeatureEngineeringService:
    """
    Service for engineering features from raw transaction data
    """
    
    def __init__(self):
        self.transaction_history = deque(maxlen=10000)
        self.user_history = {}
        self.feature_columns = []
    
    async def extract_features(self, transaction: Dict[str, Any]) -> Dict[str, Any]:
        """
        Extract all features from a transaction
        """
        features = {}
        
        # Basic transaction features
        features['amount'] = float(transaction.get('amount', 0))
        features['amount_log'] = np.log1p(features['amount'])
        
        # Transaction type (one-hot encoding)
        tx_type = transaction.get('transaction_type', 'unknown')
        tx_types = ['online', 'in_store', 'atm', 'wire_transfer', 'unknown']
        for t in tx_types:
            features[f'tx_type_{t}'] = 1 if tx_type == t else 0
        
        # Time-based features
        timestamp = transaction.get('timestamp', datetime.now())
        if isinstance(timestamp, str):
            timestamp = datetime.fromisoformat(timestamp)
        
        features['hour'] = timestamp.hour
        features['minute'] = timestamp.minute
        features['day_of_week'] = timestamp.weekday()
        features['day_of_month'] = timestamp.day
        features['month'] = timestamp.month
        features['is_weekend'] = 1 if timestamp.weekday() >= 5 else 0
        features['is_night'] = 1 if timestamp.hour < 6 or timestamp.hour > 22 else 0
        features['is_early_morning'] = 1 if 0 <= timestamp.hour < 5 else 0
        features['is_business_hours'] = 1 if 9 <= timestamp.hour < 17 else 0
        
        # Location features
        location = transaction.get('location', '')
        features['location_length'] = len(location)
        features['has_location'] = 1 if location else 0
        
        # High risk locations
        high_risk_locations = ['Nigeria', 'Russia', 'North Korea', 'Syria', 'Iran', 'Ukraine']
        features['is_high_risk_location'] = 1 if any(r in location for r in high_risk_locations) else 0
        
        # IP address features
        ip_address = transaction.get('ip_address', '')
        features['has_ip'] = 1 if ip_address else 0
        features['is_private_ip'] = 1 if ip_address.startswith(('10.', '192.168.', '172.')) else 0
        
        # Device features
        device_id = transaction.get('device_id', '')
        features['has_device'] = 1 if device_id else 0
        features['device_id_length'] = len(device_id)
        
        # Velocity features (based on history)
        user_id = transaction.get('user_id')
        features['velocity_1h'] = self._calculate_velocity(user_id, timestamp, hours=1)
        features['velocity_6h'] = self._calculate_velocity(user_id, timestamp, hours=6)
        features['velocity_24h'] = self._calculate_velocity(user_id, timestamp, hours=24)
        features['velocity_7d'] = self._calculate_velocity(user_id, timestamp, days=7)
        
        # Amount velocity
        features['amount_velocity_1h'] = self._calculate_amount_velocity(user_id, timestamp, hours=1)
        features['amount_velocity_24h'] = self._calculate_amount_velocity(user_id, timestamp, hours=24)
        
        # User history features
        features['user_total_transactions'] = len(self.user_history.get(user_id, []))
        features['user_avg_amount'] = self._calculate_user_avg_amount(user_id)
        features['user_max_amount'] = self._calculate_user_max_amount(user_id)
        features['user_std_amount'] = self._calculate_user_std_amount(user_id)
        
        # Ratio features
        if features['user_avg_amount'] > 0:
            features['amount_to_avg_ratio'] = features['amount'] / features['user_avg_amount']
        else:
            features['amount_to_avg_ratio'] = 1.0
        
        # Payment method features
        payment_method = transaction.get('payment_method', 'credit_card')
        payment_methods = ['credit_card', 'debit_card', 'paypal', 'crypto', 'bank_transfer']
        for p in payment_methods:
            features[f'payment_{p}'] = 1 if payment_method == p else 0
        
        # Merchant category features
        merchant = transaction.get('merchant_category', 'general')
        high_risk_merchants = ['gambling', 'adult', 'crypto', 'darknet', 'cashout']
        features['is_high_risk_merchant'] = 1 if merchant in high_risk_merchants else 0
        
        # Distance features (would require geolocation in production)
        features['distance_from_home'] = transaction.get('distance_from_home', 0)
        
        # International transaction
        features['is_international'] = 1 if transaction.get('is_international', False) else 0
        
        # Store features for later use
        self.feature_columns = list(features.keys())
        
        # Add to history
        self._add_to_history(transaction, features)
        
        return features
    
    def _calculate_velocity(self, user_id: Optional[str], timestamp: datetime, 
                           hours: int = 0, days: int = 0) -> int:
        """
        Calculate transaction velocity
        """
        if not user_id or user_id not in self.user_history:
            return 0
        
        delta = timedelta(hours=hours, days=days)
        start_time = timestamp - delta
        
        count = 0
        for t in self.user_history[user_id]:
            tx_time = t.get('timestamp', datetime.now())
            if isinstance(tx_time, str):
                tx_time = datetime.fromisoformat(tx_time)
            
            if tx_time >= start_time and tx_time <= timestamp:
                count += 1
        
        return count
    
    def _calculate_amount_velocity(self, user_id: Optional[str], timestamp: datetime,
                                   hours: int = 0, days: int = 0) -> float:
        """
        Calculate total amount velocity
        """
        if not user_id or user_id not in self.user_history:
            return 0.0
        
        delta = timedelta(hours=hours, days=days)
        start_time = timestamp - delta
        
        total_amount = 0.0
        for t in self.user_history[user_id]:
            tx_time = t.get('timestamp', datetime.now())
            if isinstance(tx_time, str):
                tx_time = datetime.fromisoformat(tx_time)
            
            if tx_time >= start_time and tx_time <= timestamp:
                total_amount += t.get('amount', 0)
        
        return total_amount
    
    def _calculate_user_avg_amount(self, user_id: Optional[str]) -> float:
        """
        Calculate user's average transaction amount
        """
        if not user_id or user_id not in self.user_history:
            return 0.0
        
        amounts = [t.get('amount', 0) for t in self.user_history[user_id]]
        return np.mean(amounts) if amounts else 0.0
    
    def _calculate_user_max_amount(self, user_id: Optional[str]) -> float:
        """
        Calculate user's maximum transaction amount
        """
        if not user_id or user_id not in self.user_history:
            return 0.0
        
        amounts = [t.get('amount', 0) for t in self.user_history[user_id]]
        return max(amounts) if amounts else 0.0
    
    def _calculate_user_std_amount(self, user_id: Optional[str]) -> float:
        """
        Calculate standard deviation of user's transaction amounts
        """
        if not user_id or user_id not in self.user_history:
            return 0.0
        
        amounts = [t.get('amount', 0) for t in self.user_history[user_id]]
        return np.std(amounts) if len(amounts) > 1 else 0.0
    
    def _add_to_history(self, transaction: Dict, features: Dict):
        """
        Add transaction to history for future feature calculation
        """
        # Add to global history
        self.transaction_history.append({
            'transaction_id': transaction.get('transaction_id'),
            'user_id': transaction.get('user_id'),
            'amount': features['amount'],
            'timestamp': transaction.get('timestamp', datetime.now()),
            'features': features
        })
        
        # Add to user history
        user_id = transaction.get('user_id')
        if user_id:
            if user_id not in self.user_history:
                self.user_history[user_id] = deque(maxlen=100)
            
            self.user_history[user_id].append({
                'amount': features['amount'],
                'timestamp': transaction.get('timestamp', datetime.now()),
                'transaction_id': transaction.get('transaction_id')
            })
    
    def get_feature_importance(self) -> Dict[str, float]:
        """
        Get feature importance scores (mock data for practice)
        """
        # This would normally come from trained model
        importance = {
            'amount': 0.15,
            'velocity_1h': 0.12,
            'amount_to_avg_ratio': 0.11,
            'is_high_risk_location': 0.10,
            'velocity_24h': 0.09,
            'is_high_risk_merchant': 0.08,
            'amount_velocity_1h': 0.07,
            'hour': 0.06,
            'payment_crypto': 0.05,
            'is_night': 0.05,
            'is_international': 0.04,
            'user_avg_amount': 0.03,
            'distance_from_home': 0.03,
            'is_weekend': 0.02
        }
        return importance
    
    def get_feature_names(self) -> List[str]:
        """
        Get list of all feature names
        """
        return self.feature_columns if self.feature_columns else [
            'amount', 'amount_log', 'hour', 'day_of_week', 'is_weekend', 'is_night',
            'is_high_risk_location', 'velocity_1h', 'velocity_24h', 'user_avg_amount',
            'amount_to_avg_ratio', 'is_high_risk_merchant', 'is_international'
        ]