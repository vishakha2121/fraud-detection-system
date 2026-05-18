"""
Kafka Producer Service - Send transaction data to Kafka
"""

import json
import asyncio
from typing import Dict, Any, Optional
from kafka import KafkaProducer
from kafka.errors import KafkaError
from datetime import datetime
import uuid

from ..config import settings
from ..utils.logger import setup_logger

logger = setup_logger(__name__)

class KafkaProducerService:
    """
    Service for producing messages to Kafka topics
    """
    
    def __init__(self):
        self.producer = None
        self.initialize_producer()
    
    def initialize_producer(self):
        """
        Initialize Kafka producer
        """
        try:
            self.producer = KafkaProducer(
                bootstrap_servers=settings.KAFKA_BOOTSTRAP_SERVERS,
                value_serializer=lambda v: json.dumps(v).encode('utf-8'),
                key_serializer=lambda k: k.encode('utf-8') if k else None,
                acks='all',
                retries=3,
                compression_type='gzip',
                max_request_size=10485760,  # 10MB
                linger_ms=10,
                batch_size=16384
            )
            logger.info("Kafka producer initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize Kafka producer: {e}")
            self.producer = None
    
    async def send_transaction(self, transaction: Dict[str, Any], score_result: Optional[Dict] = None) -> bool:
        """
        Send transaction to Kafka for processing
        """
        if not self.producer:
            logger.error("Producer not initialized")
            return False
        
        try:
            # Prepare message
            message = {
                'transaction': transaction,
                'score': score_result,
                'timestamp': datetime.now().isoformat(),
                'message_id': str(uuid.uuid4())
            }
            
            # Send to Kafka
            key = transaction.get('transaction_id', str(uuid.uuid4()))
            future = self.producer.send(
                settings.KAFKA_TOPIC_TRANSACTIONS,
                key=key,
                value=message
            )
            
            # Wait for confirmation
            record_metadata = future.get(timeout=10)
            
            logger.info(f"Transaction sent to Kafka: topic={record_metadata.topic}, "
                       f"partition={record_metadata.partition}, offset={record_metadata.offset}")
            return True
            
        except KafkaError as e:
            logger.error(f"Kafka error sending transaction: {e}")
            return False
        except Exception as e:
            logger.error(f"Error sending transaction to Kafka: {e}")
            return False
    
    async def send_alert(self, alert: Dict[str, Any]) -> bool:
        """
        Send alert to Kafka
        """
        if not self.producer:
            logger.error("Producer not initialized")
            return False
        
        try:
            message = {
                'alert': alert,
                'timestamp': datetime.now().isoformat(),
                'message_id': str(uuid.uuid4())
            }
            
            key = alert.get('alert_id', str(uuid.uuid4()))
            future = self.producer.send(
                settings.KAFKA_TOPIC_ALERTS,
                key=key,
                value=message
            )
            
            record_metadata = future.get(timeout=10)
            logger.info(f"Alert sent to Kafka: {record_metadata.offset}")
            return True
            
        except Exception as e:
            logger.error(f"Error sending alert to Kafka: {e}")
            return False
    
    async def send_batch(self, messages: list, topic: str) -> int:
        """
        Send multiple messages to Kafka in batch
        """
        if not self.producer:
            logger.error("Producer not initialized")
            return 0
        
        success_count = 0
        
        for message in messages:
            try:
                future = self.producer.send(
                    topic,
                    key=message.get('id', str(uuid.uuid4())),
                    value=message
                )
                future.get(timeout=5)
                success_count += 1
            except Exception as e:
                logger.error(f"Error sending batch message: {e}")
        
        logger.info(f"Sent {success_count}/{len(messages)} messages to {topic}")
        return success_count
    
    async def send_to_custom_topic(self, topic: str, key: str, value: Dict) -> bool:
        """
        Send message to a custom topic
        """
        if not self.producer:
            logger.error("Producer not initialized")
            return False
        
        try:
            future = self.producer.send(topic, key=key, value=value)
            future.get(timeout=10)
            logger.debug(f"Message sent to custom topic: {topic}")
            return True
        except Exception as e:
            logger.error(f"Error sending to {topic}: {e}")
            return False
    
    def flush(self):
        """
        Flush all pending messages
        """
        if self.producer:
            self.producer.flush()
            logger.info("Kafka producer flushed")
    
    def close(self):
        """
        Close the producer
        """
        if self.producer:
            self.producer.flush()
            self.producer.close()
            logger.info("Kafka producer closed")
    
    def get_producer_metrics(self) -> Dict:
        """
        Get producer metrics
        """
        metrics = {
            'is_initialized': self.producer is not None,
            'bootstrap_servers': settings.KAFKA_BOOTSTRAP_SERVERS,
            'topics': [
                settings.KAFKA_TOPIC_TRANSACTIONS,
                settings.KAFKA_TOPIC_ALERTS,
                settings.KAFKA_TOPIC_SCORES
            ]
        }
        
        if self.producer:
            try:
                metrics['metrics'] = self.producer.metrics()
            except:
                pass
        
        return metrics


# Global producer instance
kafka_producer_service = KafkaProducerService()