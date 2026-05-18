"""
API Tests - Test all API endpoints
"""

import pytest
from fastapi.testclient import TestClient
from datetime import datetime, timedelta
import json
import sys
import os

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.main import app
from app.config import settings

client = TestClient(app)

class TestAPI:
    """Test all API endpoints"""
    
    def test_root_endpoint(self):
        """Test root endpoint"""
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert "Fraud Detection System" in data["message"]
    
    def test_health_check(self):
        """Test health check endpoint"""
        response = client.get("/api/health")
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert "database" in data["data"]
    
    def test_score_transaction(self):
        """Test transaction scoring endpoint"""
        transaction = {
            "amount": 1500.00,
            "transaction_type": "online",
            "location": "New York, USA",
            "device_id": "test_device_123",
            "ip_address": "192.168.1.100",
            "user_id": "test_user_001",
            "payment_method": "credit_card",
            "merchant_category": "electronics"
        }
        
        response = client.post("/api/transactions/score", json=transaction)
        assert response.status_code == 200
        data = response.json()
        assert "risk_score" in data
        assert "is_fraud" in data
        assert 0 <= data["risk_score"] <= 1
    
    def test_batch_score_transactions(self):
        """Test batch transaction scoring"""
        transactions = [
            {
                "amount": 100.00,
                "transaction_type": "online",
                "location": "USA",
                "user_id": "user1"
            },
            {
                "amount": 5000.00,
                "transaction_type": "wire_transfer",
                "location": "Nigeria",
                "user_id": "user2"
            }
        ]
        
        response = client.post("/api/transactions/batch-score", json=transactions)
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert len(data["data"]) == 2
    
    def test_get_transactions(self):
        """Test get transactions endpoint"""
        response = client.get("/api/transactions/?limit=10")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
    
    def test_get_alerts(self):
        """Test get alerts endpoint"""
        response = client.get("/api/alerts/?limit=10")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
    
    def test_dashboard_stats(self):
        """Test dashboard stats endpoint"""
        response = client.get("/api/dashboard/stats")
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert "data" in data
    
    def test_model_info(self):
        """Test model info endpoint"""
        response = client.get("/api/model/info")
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert "model_name" in data["data"]
    
    def test_invalid_transaction(self):
        """Test invalid transaction data"""
        transaction = {
            "amount": -100,  # Invalid negative amount
            "transaction_type": "invalid_type"
        }
        
        response = client.post("/api/transactions/score", json=transaction)
        assert response.status_code == 422  # Validation error
    
    def test_rate_limiting(self):
        """Test rate limiting"""
        transaction = {
            "amount": 100.00,
            "transaction_type": "online"
        }
        
        # Make multiple requests
        for i in range(5):
            response = client.post("/api/transactions/score", json=transaction)
            assert response.status_code in [200, 429]
    
    def test_websocket_connection(self):
        """Test WebSocket connection"""
        with client.websocket_connect("/ws/alerts") as websocket:
            # Send a test message
            websocket.send_text("ping")
            # Should receive a response
            data = websocket.receive_json()
            assert data["type"] == "pong"
    
    def test_explain_transaction(self):
        """Test transaction explanation endpoint"""
        # First create a transaction
        transaction = {
            "amount": 5000.00,
            "transaction_type": "wire_transfer",
            "location": "International"
        }
        
        score_response = client.post("/api/transactions/score", json=transaction)
        assert score_response.status_code == 200
        tx_id = score_response.json().get("transaction_id")
        
        if tx_id:
            response = client.get(f"/api/explain/{tx_id}")
            assert response.status_code == 200
            data = response.json()
            assert data["success"] is True
    
    def test_alert_crud(self):
        """Test alert CRUD operations"""
        # Get alerts
        response = client.get("/api/alerts/")
        assert response.status_code == 200
        
        alerts = response.json()
        if alerts:
            alert_id = alerts[0]["id"]
            
            # Update alert
            update_data = {
                "status": "acknowledged",
                "resolution_note": "Test update"
            }
            response = client.put(f"/api/alerts/{alert_id}", json=update_data)
            assert response.status_code == 200
    
    def test_model_retrain(self):
        """Test model retraining endpoint"""
        response = client.post("/api/model/retrain")
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert data["data"]["status"] == "in_progress"


# Run tests
if __name__ == "__main__":
    pytest.main([__file__, "-v"])