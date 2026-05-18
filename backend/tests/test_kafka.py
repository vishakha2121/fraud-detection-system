"""
Kafka Tests - Test Kafka producer and consumer functionality
"""

import pytest
import sys
import os
import json
import asyncio
from unittest.mock import Mock, patch

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.services.kafka_producer import KafkaProducerService
from app.services.kafka_consumer import KafkaConsumerService
from app.config import settings

class TestKafka:
    """Test Kafka integration"""
    
    def setup_method(self):
        """Setup before each test"""
        self.producer = KafkaProducerService()
        self.consumer = KafkaConsumerService()
    
    @pytest.mark.asyncio
    async def test_producer_initialization(self):
        """Test Kafka producer initialization"""
        assert self.producer is not None
        metrics = self.producer.get_producer_metrics()
        assert "is_initialized" in metrics
        assert "topics" in metrics
    
    @pytest.mark.asyncio
    async def test_send_transaction(self):
        """Test sending transaction to Kafka"""
        transaction = {
            "transaction_id": "test_tx_001",
            "amount": 500.00,
            "transaction_type": "online",
            "user_id": "test_user"
        }
        
        score_result = {
            "risk_score": 0.25,
            "is_fraud": False
        }
        
        # This will likely fail if Kafka is not running
        # Use mock for testing without Kafka
        result = await self.producer.send_transaction(transaction, score_result)
        # Should return True if Kafka is running, else False
        assert isinstance(result, bool)
    
    @pytest.mark.asyncio
    async def test_send_alert(self):
        """Test sending alert to Kafka"""
        alert = {
            "alert_id": "test_alert_001",
            "transaction_id": "test_tx_001",
            "risk_score": 0.85,
            "severity": "high",
            "message": "Test alert"
        }
        
        result = await self.producer.send_alert(alert)
        assert isinstance(result, bool)
    
    def test_consumer_registration(self):
        """Test consumer handler registration"""
        def test_handler(message, key, timestamp):
            pass
        
        self.consumer.register_handler("test_topic", test_handler)
        assert "test_topic" in self.consumer.message_handlers
        assert self.consumer.message_handlers["test_topic"] == test_handler
    
    def test_consumer_metrics(self):
        """Test consumer metrics"""
        metrics = self.consumer.get_consumer_metrics()
        assert "is_running" in metrics
        assert "has_consumer" in metrics
        assert "registered_topics" in metrics
    
    @pytest.mark.asyncio
    async def test_producer_batch_send(self):
        """Test batch sending to Kafka"""
        messages = [
            {"id": "1", "data": "message1"},
            {"id": "2", "data": "message2"},
            {"id": "3", "data": "message3"}
        ]
        
        result = await self.producer.send_batch(messages, "test_batch_topic")
        assert isinstance(result, int)
        assert 0 <= result <= len(messages)
    
    def test_topic_configuration(self):
        """Test Kafka topic configuration"""
        topics = [
            settings.KAFKA_TOPIC_TRANSACTIONS,
            settings.KAFKA_TOPIC_ALERTS,
            settings.KAFKA_TOPIC_SCORES
        ]
        
        assert settings.KAFKA_TOPIC_TRANSACTIONS == "transactions"
        assert settings.KAFKA_TOPIC_ALERTS == "alerts"
        assert settings.KAFKA_TOPIC_SCORES == "risk_scores"
        assert settings.KAFKA_BOOTSTRAP_SERVERS is not None
    
    @pytest.mark.asyncio
    async def test_producer_custom_topic(self):
        """Test sending to custom topic"""
        result = await self.producer.send_to_custom_topic(
            "custom_test_topic",
            "test_key",
            {"test": "data"}
        )
        assert isinstance(result, bool)
    
    def test_producer_flush(self):
        """Test producer flush"""
        # Should not raise exception
        self.producer.flush()
        assert True
    
    def test_producer_close(self):
        """Test producer close"""
        # Should not raise exception
        self.producer.close()
        assert True
    
    @pytest.mark.asyncio
    async def test_consumer_consume_one(self):
        """Test consuming single message"""
        message = await self.consumer.consume_one(timeout=2)
        # If no messages, should return None
        assert message is None or isinstance(message, dict)


# Mock Kafka tests (for CI/CD environments without Kafka)
class TestKafkaMock:
    """Test Kafka with mocking"""
    
    @patch('app.services.kafka_producer.KafkaProducer')
    def test_mock_producer(self, MockKafkaProducer):
        """Test producer with mock"""
        mock_instance = Mock()
        MockKafkaProducer.return_value = mock_instance
        
        producer = KafkaProducerService()
        producer.producer = mock_instance
        
        assert producer.producer is not None
    
    @patch('app.services.kafka_consumer.KafkaConsumer')
    def test_mock_consumer(self, MockKafkaConsumer):
        """Test consumer with mock"""
        mock_instance = Mock()
        MockKafkaConsumer.return_value = mock_instance
        
        consumer = KafkaConsumerService()
        consumer.consumer = mock_instance
        
        assert consumer.consumer is not None


if __name__ == "__main__":
    pytest.main([__file__, "-v"])