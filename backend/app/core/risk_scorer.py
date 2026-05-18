"""
Risk Scorer - Calculate comprehensive risk scores
"""

import numpy as np
from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta

from ..config import settings
from ..utils.logger import setup_logger

logger = setup_logger(__name__)

class RiskScorer:
    """
    Calculate comprehensive risk scores combining multiple factors
    """
    
    def __init__(self):
        self.weights = {
            'ml_score': 0.40,
            'anomaly_score': 0.25,
            'velocity_score': 0.15,
            'location_score': 0.10,
            'amount_score': 0.05,
            'time_score': 0.05
        }
    
    def calculate_risk_score(self, transaction: Dict[str, Any], 
                            ml_prediction: Dict[str, Any],
                            anomaly_result: Dict[str, Any]) -> Dict[str, Any]:
        """
        Calculate comprehensive risk score using multiple factors
        """
        # Get individual scores
        scores = {}
        
        # ML model score
        scores['ml_score'] = ml_prediction.get('fraud_probability', 0.5)
        
        # Anomaly score
        scores['anomaly_score'] = anomaly_result.get('anomaly_score', 0)
        
        # Velocity score
        scores['velocity_score'] = self.calculate_velocity_score(transaction)
        
        # Location score
        scores['location_score'] = self.calculate_location_score(transaction)
        
        # Amount score
        scores['amount_score'] = self.calculate_amount_score(transaction)
        
        # Time score
        scores['time_score'] = self.calculate_time_score(transaction)
        
        # Calculate weighted total
        total_risk = sum(scores[key] * self.weights[key] for key in scores)
        
        # Apply additional factors
        total_risk = self.apply_risk_multipliers(transaction, total_risk)
        
        # Ensure score is between 0 and 1
        total_risk = min(max(total_risk, 0), 1)
        
        # Determine risk level
        if total_risk >= settings.HIGH_RISK_THRESHOLD:
            risk_level = "high"
            recommended_action = "block"
        elif total_risk >= settings.MEDIUM_RISK_THRESHOLD:
            risk_level = "medium"
            recommended_action = "review"
        elif total_risk >= settings.LOW_RISK_THRESHOLD:
            risk_level = "low"
            recommended_action = "monitor"
        else:
            risk_level = "minimal"
            recommended_action = "allow"
        
        return {
            'total_risk_score': float(total_risk),
            'risk_level': risk_level,
            'recommended_action': recommended_action,
            'component_scores': scores,
            'weights_used': self.weights,
            'timestamp': datetime.now().isoformat()
        }
    
    def calculate_velocity_score(self, transaction: Dict[str, Any]) -> float:
        """
        Calculate risk based on transaction velocity
        """
        velocity_1h = transaction.get('velocity_1h', 0)
        velocity_24h = transaction.get('velocity_24h', 0)
        
        # Score based on number of transactions
        if velocity_1h > 10:
            score = 0.9
        elif velocity_1h > 5:
            score = 0.7
        elif velocity_1h > 2:
            score = 0.4
        else:
            score = 0.1
        
        # Adjust for 24h velocity
        if velocity_24h > 50:
            score = min(score + 0.2, 1.0)
        elif velocity_24h > 20:
            score = min(score + 0.1, 1.0)
        
        return float(score)
    
    def calculate_location_score(self, transaction: Dict[str, Any]) -> float:
        """
        Calculate risk based on location
        """
        location = transaction.get('location', '')
        ip_address = transaction.get('ip_address', '')
        
        # High risk countries
        high_risk_countries = ['NG', 'RU', 'KP', 'SY', 'IR', 'UA', 'PK']
        
        score = 0.0
        for country in high_risk_countries:
            if country in location or country in ip_address:
                score += 0.3
        
        # Check for VPN/Proxy (simplified)
        if 'vpn' in ip_address.lower() or 'proxy' in ip_address.lower():
            score += 0.2
        
        # Check for location mismatch (would need IP geolocation in production)
        if transaction.get('location_mismatch', False):
            score += 0.3
        
        return float(min(score, 1.0))
    
    def calculate_amount_score(self, transaction: Dict[str, Any]) -> float:
        """
        Calculate risk based on transaction amount
        """
        amount = transaction.get('amount', 0)
        user_id = transaction.get('user_id')
        
        # Base score on amount
        if amount > 10000:
            score = 0.9
        elif amount > 5000:
            score = 0.7
        elif amount > 1000:
            score = 0.4
        elif amount > 500:
            score = 0.2
        else:
            score = 0.1
        
        # Adjust based on user's average (would need user history)
        user_avg = transaction.get('user_avg_amount', 500)
        if user_avg > 0 and amount > user_avg * 5:
            score = min(score + 0.3, 1.0)
        elif user_avg > 0 and amount > user_avg * 2:
            score = min(score + 0.1, 1.0)
        
        return float(score)
    
    def calculate_time_score(self, transaction: Dict[str, Any]) -> float:
        """
        Calculate risk based on transaction time
        """
        timestamp = transaction.get('timestamp', datetime.now())
        if isinstance(timestamp, str):
            timestamp = datetime.fromisoformat(timestamp)
        
        hour = timestamp.hour
        day = timestamp.weekday()
        
        # Risk by hour
        if hour < 4:  # Late night
            score = 0.8
        elif hour < 6:  # Early morning
            score = 0.6
        elif hour > 22:  # Late evening
            score = 0.5
        elif hour > 20:  # Evening
            score = 0.3
        else:
            score = 0.1
        
        # Weekend adjustment
        if day >= 5:  # Weekend
            score = min(score + 0.1, 1.0)
        
        # Holiday adjustment (simplified)
        if transaction.get('is_holiday', False):
            score = min(score + 0.2, 1.0)
        
        return float(score)
    
    def apply_risk_multipliers(self, transaction: Dict[str, Any], current_risk: float) -> float:
        """
        Apply risk multipliers based on special conditions
        """
        risk = current_risk
        
        # New device multiplier
        if transaction.get('is_new_device', False):
            risk *= 1.2
        
        # New payment method
        if transaction.get('is_new_payment_method', False):
            risk *= 1.15
        
        # International transaction
        if transaction.get('is_international', False):
            risk *= 1.25
        
        # Unusual merchant category
        unusual_merchants = ['gambling', 'adult', 'crypto']
        merchant = transaction.get('merchant_category', '')
        if merchant in unusual_merchants:
            risk *= 1.3
        
        return min(risk, 1.0)
    
    def get_risk_factors(self, transaction: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Get detailed risk factors for explainability
        """
        factors = []
        
        # Amount factor
        amount = transaction.get('amount', 0)
        if amount > 5000:
            factors.append({
                'factor': 'high_amount',
                'impact': 'positive',
                'description': f'Transaction amount ${amount:,.2f} is unusually high',
                'weight': 0.3
            })
        
        # Time factor
        timestamp = transaction.get('timestamp', datetime.now())
        if isinstance(timestamp, str):
            timestamp = datetime.fromisoformat(timestamp)
        if timestamp.hour < 5 or timestamp.hour > 22:
            factors.append({
                'factor': 'unusual_time',
                'impact': 'positive',
                'description': f'Transaction at unusual hour ({timestamp.hour}:00)',
                'weight': 0.2
            })
        
        # Velocity factor
        velocity = transaction.get('velocity_1h', 0)
        if velocity > 5:
            factors.append({
                'factor': 'high_velocity',
                'impact': 'positive',
                'description': f'{velocity} transactions in the last hour',
                'weight': 0.25
            })
        
        # Location factor
        location = transaction.get('location', '')
        if location and 'Russia' in location or 'Nigeria' in location:
            factors.append({
                'factor': 'high_risk_location',
                'impact': 'positive',
                'description': f'Transaction from high-risk location: {location}',
                'weight': 0.35
            })
        
        return factors