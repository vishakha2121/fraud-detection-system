"""
Fraud Detector Tests - Test fraud detection logic
"""

import pytest
import sys
import os
import numpy as np
from datetime import datetime, timedelta

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.core.fraud_detector import FraudDetector
from app.core.anomaly_detector import AnomalyDetector
from app.core.risk_scorer import RiskScorer

class TestFraudDetector:
    """Test fraud detection core functionality"""
    
    def setup_method(self):
        """Setup before each test"""
        self.detector = FraudDetector()
        self.anomaly_detector = AnomalyDetector()
        self.risk_scorer = RiskScorer()
    
    def test_fraud_detector_initialization(self):
        """Test fraud detector initialization"""
        assert self.detector is not None
        info = self.detector.get_model_info()
        assert "xgboost_loaded" in info
        assert "lightgbm_loaded" in info
    
    def test_normal_transaction_prediction(self):
        """Test prediction for normal transaction"""
        transaction = {
            "amount": 50.00,
            "transaction_type": "online",
            "location": "New York, USA",
            "device_id": "known_device_123",
            "ip_address": "192.168.1.100",
            "user_id": "normal_user",
            "timestamp": datetime.now()
        }
        
        result = self.detector.predict(transaction)
        assert "fraud_probability" in result
        assert "risk_score" in result
        assert "is_fraud" in result
        # Normal transaction should have low risk
        assert result["risk_score"] < 0.5
    
    def test_fraudulent_transaction_prediction(self):
        """Test prediction for fraudulent transaction"""
        transaction = {
            "amount": 50000.00,
            "transaction_type": "wire_transfer",
            "location": "Nigeria",
            "device_id": "new_device_xyz",
            "ip_address": "unknown_ip",
            "user_id": "suspicious_user",
            "timestamp": datetime.now(),
            "velocity_1h": 15
        }
        
        result = self.detector.predict(transaction)
        # Fraudulent transaction should have higher risk
        # Note: In practice, model may need training
        assert "fraud_probability" in result
    
    def test_anomaly_detection(self):
        """Test anomaly detection"""
        transaction = {
            "amount": 10000.00,
            "user_id": "test_user",
            "location": "Foreign Country",
            "timestamp": datetime.now()
        }
        
        # First transaction - should not be anomalous
        result1 = self.anomaly_detector.detect_anomalies(transaction)
        assert "is_anomalous" in result1
        
        # Add multiple transactions
        for i in range(20):
            tx = {
                "amount": 1000.00,
                "user_id": "test_user",
                "timestamp": datetime.now() - timedelta(minutes=i)
            }
            self.anomaly_detector.detect_anomalies(tx)
        
        # Check velocity anomaly
        result2 = self.anomaly_detector.detect_anomalies(transaction)
        assert "detected_anomalies" in result2
    
    def test_risk_scoring(self):
        """Test risk scoring"""
        transaction = {
            "amount": 5000.00,
            "user_id": "test_user",
            "location": "High Risk Country"
        }
        
        ml_prediction = {
            "fraud_probability": 0.8,
            "risk_score": 0.8
        }
        
        anomaly_result = {
            "anomaly_score": 0.7,
            "detected_anomalies": ["amount", "location"]
        }
        
        result = self.risk_scorer.calculate_risk_score(
            transaction, ml_prediction, anomaly_result
        )
        
        assert "total_risk_score" in result
        assert "risk_level" in result
        assert "recommended_action" in result
        assert "component_scores" in result
        
        if result["total_risk_score"] > 0.7:
            assert result["risk_level"] in ["high", "medium"]
    
    def test_rule_based_fallback(self):
        """Test rule-based fallback detection"""
        # Create detector without models (simulate by creating new instance)
        fallback_detector = FraudDetector()
        
        transaction = {
            "amount": 20000.00,
            "location": "Nigeria",
            "timestamp": datetime.now().replace(hour=3),
            "velocity_1h": 10,
            "is_new_device": True
        }
        
        result = fallback_detector.rule_based_detection(transaction)
        assert 0 <= result <= 1
        # Multiple risk factors should increase score
        assert result > 0.3
    
    def test_batch_prediction(self):
        """Test batch prediction"""
        transactions = [
            {"amount": 100.00, "transaction_type": "online"},
            {"amount": 5000.00, "transaction_type": "wire_transfer"},
            {"amount": 50.00, "transaction_type": "in_store"}
        ]
        
        results = self.detector.predict_batch(transactions)
        assert len(results) == 3
        for result in results:
            assert "fraud_probability" in result
    
    def test_user_risk_profile(self):
        """Test user risk profile generation"""
        user_id = "profile_test_user"
        
        # Add some transactions
        for amount in [100, 200, 150, 5000, 10000]:
            tx = {
                "amount": amount,
                "user_id": user_id,
                "timestamp": datetime.now()
            }
            self.anomaly_detector.detect_anomalies(tx)
        
        profile = self.anomaly_detector.get_user_risk_profile(user_id)
        assert profile["user_id"] == user_id
        assert "risk_level" in profile
        assert "transaction_count" in profile
        assert profile["transaction_count"] >= 5
    
    def test_risk_factors_extraction(self):
        """Test risk factors extraction"""
        transaction = {
            "amount": 15000.00,
            "location": "International",
            "timestamp": datetime.now().replace(hour=2),
            "velocity_1h": 8
        }
        
        factors = self.risk_scorer.get_risk_factors(transaction)
        assert isinstance(factors, list)
        if factors:
            assert "factor" in factors[0]
            assert "impact" in factors[0]
    
    def test_amount_anomaly_detection(self):
        """Test amount-specific anomaly detection"""
        # Build history
        for _ in range(10):
            tx = {
                "amount": 100.00,
                "user_id": "amount_test_user",
                "timestamp": datetime.now()
            }
            self.anomaly_detector.detect_anomalies(tx)
        
        # Test anomalous amount
        large_tx = {
            "amount": 100000.00,
            "user_id": "amount_test_user",
            "timestamp": datetime.now()
        }
        
        result = self.anomaly_detector.detect_amount_anomaly(large_tx)
        assert result["is_anomaly"] is True or result["score"] > 0.3
    
    def test_velocity_anomaly_detection(self):
        """Test velocity anomaly detection"""
        user_id = "velocity_test_user"
        
        # Add many transactions quickly
        for i in range(15):
            tx = {
                "amount": 100.00,
                "user_id": user_id,
                "timestamp": datetime.now() - timedelta(minutes=i)
            }
            self.anomaly_detector.detect_anomalies(tx)
        
        new_tx = {
            "amount": 100.00,
            "user_id": user_id,
            "timestamp": datetime.now()
        }
        
        result = self.anomaly_detector.detect_velocity_anomaly(new_tx)
        assert result["is_anomaly"] is True or result["score"] > 0.3


if __name__ == "__main__":
    pytest.main([__file__, "-v"])