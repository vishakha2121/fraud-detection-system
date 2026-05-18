"""
Real-time Scoring Service - Score transactions in real-time
"""

import asyncio
from typing import Dict, Any, Optional
from datetime import datetime
import json

from ..core.fraud_detector import FraudDetector
from ..core.anomaly_detector import AnomalyDetector
from ..core.risk_scorer import RiskScorer
from ..services.feature_engineering import FeatureEngineeringService
from ..services.alert_service import AlertService
from ..utils.logger import setup_logger
from ..config import settings

logger = setup_logger(__name__)

class RealTimeScoringService:
    """
    Service for real-time transaction scoring
    """
    
    def __init__(self):
        self.fraud_detector = FraudDetector()
        self.anomaly_detector = AnomalyDetector()
        self.risk_scorer = RiskScorer()
        self.feature_engineer = FeatureEngineeringService()
        self.alert_service = AlertService()
        self.score_cache = {}
    
    async def score_transaction(self, transaction: Dict[str, Any]) -> Dict[str, Any]:
        """
        Score a transaction in real-time
        """
        start_time = datetime.now()
        
        try:
            # Extract features
            features = await self.feature_engineer.extract_features(transaction)
            
            # Get ML prediction
            ml_prediction = self.fraud_detector.predict(transaction)
            
            # Detect anomalies
            anomaly_result = self.anomaly_detector.detect_anomalies(transaction)
            
            # Calculate comprehensive risk score
            risk_result = self.risk_scorer.calculate_risk_score(
                transaction, ml_prediction, anomaly_result
            )
            
            # Combine results
            result = {
                'transaction_id': transaction.get('transaction_id'),
                'risk_score': risk_result['total_risk_score'],
                'is_fraud': risk_result['total_risk_score'] >= settings.FRAUD_THRESHOLD,
                'fraud_probability': ml_prediction['fraud_probability'],
                'risk_level': risk_result['risk_level'],
                'recommended_action': risk_result['recommended_action'],
                'explanation': {
                    'ml_score': ml_prediction['fraud_probability'],
                    'anomaly_score': anomaly_result['anomaly_score'],
                    'risk_factors': risk_result['component_scores'],
                    'detected_anomalies': anomaly_result['detected_anomalies']
                },
                'features_used': features,
                'processing_time_ms': (datetime.now() - start_time).total_seconds() * 1000,
                'timestamp': datetime.now().isoformat()
            }
            
            # Cache the result
            self.score_cache[transaction.get('transaction_id')] = result
            
            # Create alert if high risk
            if result['is_fraud'] or result['risk_level'] == 'high':
                await self.alert_service.create_alert(
                    transaction_id=transaction.get('transaction_id'),
                    risk_score=result['risk_score'],
                    explanation=result['explanation']
                )
            
            logger.info(f"Transaction scored: {result['transaction_id']} - Risk: {result['risk_score']:.2f}")
            return result
            
        except Exception as e:
            logger.error(f"Error scoring transaction: {e}")
            return {
                'transaction_id': transaction.get('transaction_id'),
                'risk_score': 0.5,
                'is_fraud': False,
                'fraud_probability': 0.5,
                'risk_level': 'unknown',
                'error': str(e),
                'timestamp': datetime.now().isoformat()
            }
    
    async def score_batch(self, transactions: list) -> list:
        """
        Score multiple transactions in batch
        """
        tasks = [self.score_transaction(tx) for tx in transactions]
        results = await asyncio.gather(*tasks)
        return results
    
    async def get_explanation(self, transaction_id: str) -> Optional[Dict]:
        """
        Get explanation for a scored transaction
        """
        # Check cache first
        if transaction_id in self.score_cache:
            return self.score_cache[transaction_id].get('explanation')
        
        return None
    
    async def get_realtime_stats(self) -> Dict:
        """
        Get real-time scoring statistics
        """
        recent_scores = list(self.score_cache.values())[-100:]
        
        if not recent_scores:
            return {
                'total_scored': 0,
                'avg_risk_score': 0,
                'high_risk_count': 0,
                'fraud_rate': 0
            }
        
        avg_risk = sum(s['risk_score'] for s in recent_scores) / len(recent_scores)
        high_risk = sum(1 for s in recent_scores if s['risk_score'] > 0.7)
        fraud_count = sum(1 for s in recent_scores if s['is_fraud'])
        
        return {
            'total_scored': len(self.score_cache),
            'recent_scored': len(recent_scores),
            'avg_risk_score': round(avg_risk, 3),
            'high_risk_count': high_risk,
            'fraud_rate': round(fraud_count / len(recent_scores), 3) if recent_scores else 0,
            'timestamp': datetime.now().isoformat()
        }
    
    def clear_cache(self):
        """
        Clear the score cache
        """
        self.score_cache.clear()
        logger.info("Score cache cleared")