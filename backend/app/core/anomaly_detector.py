"""
Anomaly Detector - Detect anomalies in transaction patterns
"""

import numpy as np
from typing import Dict, Any, List, Tuple
from datetime import datetime, timedelta
from collections import deque
import pandas as pd
from scipy import stats

from ..utils.logger import setup_logger

logger = setup_logger(__name__)

class AnomalyDetector:
    """
    Detect anomalies in transaction patterns using statistical methods
    """
    
    def __init__(self):
        self.transaction_history = deque(maxlen=10000)
        self.user_history = {}
        
    def detect_anomalies(self, transaction: Dict[str, Any]) -> Dict[str, Any]:
        """
        Detect anomalies in a transaction
        """
        anomalies = []
        anomaly_scores = {}
        
        # Amount anomaly
        amount_anomaly = self.detect_amount_anomaly(transaction)
        if amount_anomaly['is_anomaly']:
            anomalies.append("amount")
            anomaly_scores['amount'] = amount_anomaly['score']
        
        # Frequency anomaly
        freq_anomaly = self.detect_frequency_anomaly(transaction)
        if freq_anomaly['is_anomaly']:
            anomalies.append("frequency")
            anomaly_scores['frequency'] = freq_anomaly['score']
        
        # Location anomaly
        location_anomaly = self.detect_location_anomaly(transaction)
        if location_anomaly['is_anomaly']:
            anomalies.append("location")
            anomaly_scores['location'] = location_anomaly['score']
        
        # Time anomaly
        time_anomaly = self.detect_time_anomaly(transaction)
        if time_anomaly['is_anomaly']:
            anomalies.append("time")
            anomaly_scores['time'] = time_anomaly['score']
        
        # Velocity anomaly
        velocity_anomaly = self.detect_velocity_anomaly(transaction)
        if velocity_anomaly['is_anomaly']:
            anomalies.append("velocity")
            anomaly_scores['velocity'] = velocity_anomaly['score']
        
        # Calculate overall anomaly score
        overall_score = np.mean(list(anomaly_scores.values())) if anomaly_scores else 0
        
        # Determine if transaction is anomalous
        is_anomalous = overall_score > 0.5 or len(anomalies) >= 2
        
        # Add to history
        self.transaction_history.append({
            'amount': transaction.get('amount', 0),
            'user_id': transaction.get('user_id'),
            'location': transaction.get('location'),
            'timestamp': transaction.get('timestamp', datetime.now()),
            'anomaly_score': overall_score
        })
        
        # Update user history
        user_id = transaction.get('user_id')
        if user_id:
            if user_id not in self.user_history:
                self.user_history[user_id] = deque(maxlen=100)
            self.user_history[user_id].append(transaction)
        
        return {
            'is_anomalous': is_anomalous,
            'anomaly_score': float(overall_score),
            'detected_anomalies': anomalies,
            'anomaly_scores': anomaly_scores,
            'confidence': float(overall_score)
        }
    
    def detect_amount_anomaly(self, transaction: Dict[str, Any]) -> Dict[str, Any]:
        """
        Detect if transaction amount is anomalous
        """
        amount = transaction.get('amount', 0)
        user_id = transaction.get('user_id')
        
        # Get user's historical amounts
        historical_amounts = []
        if user_id and user_id in self.user_history:
            historical_amounts = [t.get('amount', 0) for t in self.user_history[user_id]]
        
        if len(historical_amounts) < 5:
            # Use global statistics
            global_amounts = [t['amount'] for t in self.transaction_history][-100:]
            if global_amounts:
                mean = np.mean(global_amounts)
                std = np.std(global_amounts)
            else:
                mean, std = 500, 200  # Default values
        else:
            mean = np.mean(historical_amounts)
            std = np.std(historical_amounts)
        
        if std == 0:
            std = mean * 0.1
        
        # Calculate z-score
        z_score = abs(amount - mean) / std
        
        # Determine if anomaly
        is_anomaly = z_score > 3
        score = min(1.0, z_score / 5)  # Normalize to 0-1
        
        return {
            'is_anomaly': is_anomaly,
            'score': float(score),
            'z_score': float(z_score),
            'mean': float(mean),
            'std': float(std)
        }
    
    def detect_frequency_anomaly(self, transaction: Dict[str, Any]) -> Dict[str, Any]:
        """
        Detect if transaction frequency is anomalous
        """
        user_id = transaction.get('user_id')
        
        if not user_id or user_id not in self.user_history:
            return {'is_anomaly': False, 'score': 0.0}
        
        # Get recent transactions
        recent = [t for t in self.user_history[user_id] 
                 if t.get('timestamp', datetime.now()) > datetime.now() - timedelta(hours=1)]
        
        frequency = len(recent)
        
        # Check if too many transactions in short time
        is_anomaly = frequency > 10
        score = min(1.0, frequency / 20)
        
        return {
            'is_anomaly': is_anomaly,
            'score': float(score),
            'frequency': frequency
        }
    
    def detect_location_anomaly(self, transaction: Dict[str, Any]) -> Dict[str, Any]:
        """
        Detect if transaction location is anomalous
        """
        location = transaction.get('location', '')
        user_id = transaction.get('user_id')
        
        if not user_id or user_id not in self.user_history:
            return {'is_anomaly': False, 'score': 0.0}
        
        # Get user's common locations
        user_locations = [t.get('location') for t in self.user_history[user_id] if t.get('location')]
        
        if not user_locations:
            return {'is_anomaly': False, 'score': 0.0}
        
        # Check if location is new
        is_new_location = location not in user_locations
        score = 0.7 if is_new_location else 0.0
        
        return {
            'is_anomaly': is_new_location,
            'score': float(score),
            'is_new_location': is_new_location
        }
    
    def detect_time_anomaly(self, transaction: Dict[str, Any]) -> Dict[str, Any]:
        """
        Detect if transaction time is anomalous
        """
        timestamp = transaction.get('timestamp', datetime.now())
        if isinstance(timestamp, str):
            timestamp = datetime.fromisoformat(timestamp)
        
        hour = timestamp.hour
        
        # Unusual hours (1 AM - 5 AM)
        is_unusual_hour = hour < 5 or hour > 23
        score = 0.6 if is_unusual_hour else 0.0
        
        return {
            'is_anomaly': is_unusual_hour,
            'score': float(score),
            'hour': hour
        }
    
    def detect_velocity_anomaly(self, transaction: Dict[str, Any]) -> Dict[str, Any]:
        """
        Detect velocity anomaly (too many transactions in short period)
        """
        user_id = transaction.get('user_id')
        amount = transaction.get('amount', 0)
        
        if not user_id or user_id not in self.user_history:
            return {'is_anomaly': False, 'score': 0.0}
        
        # Calculate total amount in last hour
        last_hour = datetime.now() - timedelta(hours=1)
        recent_amounts = [t.get('amount', 0) for t in self.user_history[user_id] 
                         if t.get('timestamp', datetime.now()) > last_hour]
        
        total_amount = sum(recent_amounts) + amount
        transaction_count = len(recent_amounts) + 1
        
        # Check velocity
        is_anomaly = total_amount > 50000 or transaction_count > 20
        score = min(1.0, (total_amount / 50000) + (transaction_count / 20)) / 2
        
        return {
            'is_anomaly': is_anomaly,
            'score': float(score),
            'total_amount': float(total_amount),
            'transaction_count': transaction_count
        }
    
    def get_user_risk_profile(self, user_id: str) -> Dict[str, Any]:
        """
        Get risk profile for a user
        """
        if user_id not in self.user_history:
            return {
                'user_id': user_id,
                'risk_level': 'unknown',
                'transaction_count': 0,
                'avg_amount': 0,
                'common_locations': [],
                'anomaly_count': 0
            }
        
        user_transactions = list(self.user_history[user_id])
        
        # Calculate statistics
        amounts = [t.get('amount', 0) for t in user_transactions]
        locations = [t.get('location') for t in user_transactions if t.get('location')]
        
        # Count anomalies
        anomaly_count = sum(1 for t in user_transactions if t.get('anomaly_score', 0) > 0.5)
        
        # Determine risk level
        anomaly_rate = anomaly_count / len(user_transactions) if user_transactions else 0
        if anomaly_rate > 0.3:
            risk_level = 'high'
        elif anomaly_rate > 0.1:
            risk_level = 'medium'
        else:
            risk_level = 'low'
        
        return {
            'user_id': user_id,
            'risk_level': risk_level,
            'transaction_count': len(user_transactions),
            'avg_amount': float(np.mean(amounts)) if amounts else 0,
            'max_amount': float(max(amounts)) if amounts else 0,
            'common_locations': list(set(locations))[:5],
            'anomaly_count': anomaly_count,
            'anomaly_rate': float(anomaly_rate)
        }