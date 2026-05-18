"""
Kafka Consumer Service - Consume transaction messages from Kafka
"""

import json
import asyncio
from typing import Dict, Any, Callable, Optional
from kafka import KafkaConsumer
from kafka.errors import KafkaError
import threading
from datetime import datetime

from ..config import settings
from ..utils.logger import setup_logger

logger = setup_logger(__name__)

class KafkaConsumerService:
    """
    Service for consuming messages from Kafka topics
    """
    
    def __init__(self):
        self.consumer = None
        self.is_running = False
        self.consumer_thread = None
        self.message_handlers = {}
        self.initialize_consumer()
    
    def initialize_consumer(self):
        """
        Initialize Kafka consumer
        """
        try:
            self.consumer = KafkaConsumer(
                settings.KAFKA_TOPIC_TRANSACTIONS,
                bootstrap_servers=settings.KAFKA_BOOTSTRAP_SERVERS,
                group_id=settings.KAFKA_CONSUMER_GROUP,
                value_deserializer=lambda v: json.loads(v.decode('utf-8')),
                key_deserializer=lambda k: k.decode('utf-8') if k else None,
                auto_offset_reset='latest',
                enable_auto_commit=True,
                auto_commit_interval_ms=1000,
                max_poll_records=100,
                consumer_timeout_ms=1000
            )
            logger.info("Kafka consumer initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize Kafka consumer: {e}")
            self.consumer = None
    
    def register_handler(self, topic: str, handler: Callable):
        """
        Register a message handler for a specific topic
        """
        self.message_handlers[topic] = handler
        logger.info(f"Registered handler for topic: {topic}")
    
    def start_consuming(self):
        """
        Start consuming messages in a background thread
        """
        if not self.consumer:
            logger.error("Consumer not initialized")
            return
        
        if self.is_running:
            logger.warning("Consumer already running")
            return
        
        self.is_running = True
        self.consumer_thread = threading.Thread(target=self._consume_loop, daemon=True)
        self.consumer_thread.start()
        logger.info("Kafka consumer started")
    
    def _consume_loop(self):
        """
        Main consumption loop
        """
        while self.is_running:
            try:
                # Poll for messages
                messages = self.consumer.poll(timeout_ms=1000, max_records=50)
                
                for topic_partition, records in messages.items():
                    topic = topic_partition.topic
                    handler = self.message_handlers.get(topic)
                    
                    if handler:
                        for record in records:
                            try:
                                # Process message
                                handler(record.value, record.key, record.timestamp)
                                logger.debug(f"Processed message from {topic}: {record.key}")
                            except Exception as e:
                                logger.error(f"Error processing message: {e}")
                    else:
                        logger.warning(f"No handler registered for topic: {topic}")
                
            except KafkaError as e:
                logger.error(f"Kafka error in consume loop: {e}")
            except Exception as e:
                logger.error(f"Unexpected error in consume loop: {e}")
            
            # Small sleep to prevent CPU spinning
            asyncio.sleep(0.1)
    
    def stop_consuming(self):
        """
        Stop consuming messages
        """
        self.is_running = False
        if self.consumer_thread:
            self.consumer_thread.join(timeout=5)
        if self.consumer:
            self.consumer.close()
        logger.info("Kafka consumer stopped")
    
    async def consume_one(self, timeout: int = 5) -> Optional[Dict]:
        """
        Consume a single message (async version)
        """
        if not self.consumer:
            return None
        
        try:
            messages = self.consumer.poll(timeout_ms=timeout * 1000, max_records=1)
            for records in messages.values():
                for record in records:
                    return {
                        'key': record.key,
                        'value': record.value,
                        'timestamp': record.timestamp,
                        'topic': record.topic,
                        'partition': record.partition,
                        'offset': record.offset
                    }
        except Exception as e:
            logger.error(f"Error consuming message: {e}")
        
        return None
    
    def get_consumer_metrics(self) -> Dict:
        """
        Get consumer metrics
        """
        metrics = {
            'is_running': self.is_running,
            'has_consumer': self.consumer is not None,
            'registered_topics': list(self.message_handlers.keys()),
            'subscription': None,
            'assignment': None
        }
        
        if self.consumer:
            try:
                metrics['subscription'] = list(self.consumer.subscription())
                metrics['assignment'] = [str(p) for p in self.consumer.assignment()]
            except:
                pass
        
        return metrics


# Global consumer instance
kafka_consumer_service = KafkaConsumerService()

async def start_kafka_consumer():
    """
    Start the global Kafka consumer
    """
    kafka_consumer_service.start_consuming()

async def stop_kafka_consumer():
    """
    Stop the global Kafka consumer
    """
    kafka_consumer_service.stop_consuming()