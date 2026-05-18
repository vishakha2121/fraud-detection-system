"""
Kafka Consumer - Standalone consumer for processing messages
"""

import json
from kafka import KafkaConsumer
from kafka.errors import KafkaError
import threading
import time

# Kafka configuration
KAFKA_BOOTSTRAP_SERVERS = 'localhost:9092'
TOPIC_TRANSACTIONS = 'transactions'
TOPIC_ALERTS = 'alerts'
CONSUMER_GROUP = 'fraud-detection-group'

class TransactionConsumer:
    """Consumer for processing transaction messages"""
    
    def __init__(self):
        self.consumer = None
        self.is_running = False
        self.consumer_thread = None
        self.message_count = 0
        self.initialize()
    
    def initialize(self):
        """Initialize Kafka consumer"""
        try:
            self.consumer = KafkaConsumer(
                TOPIC_TRANSACTIONS,
                TOPIC_ALERTS,
                bootstrap_servers=KAFKA_BOOTSTRAP_SERVERS,
                group_id=CONSUMER_GROUP,
                value_deserializer=lambda v: json.loads(v.decode('utf-8')),
                key_deserializer=lambda k: k.decode('utf-8') if k else None,
                auto_offset_reset='earliest',
                enable_auto_commit=True,
                auto_commit_interval_ms=1000
            )
            print("Kafka consumer initialized")
        except Exception as e:
            print(f"Error initializing consumer: {e}")
            self.consumer = None
    
    def process_transaction(self, transaction):
        """Process a transaction message"""
        print(f"Processing transaction: {transaction.get('transaction', {}).get('transaction_id')}")
        
        # Simulate fraud detection
        amount = transaction.get('transaction', {}).get('amount', 0)
        location = transaction.get('transaction', {}).get('location', '')
        
        # Simple rule-based detection
        is_fraud = False
        risk_score = 0.0
        
        if amount > 5000:
            risk_score += 0.3
        if 'Nigeria' in location or 'Russia' in location:
            risk_score += 0.4
        
        if risk_score > 0.5:
            is_fraud = True
        
        print(f"  Amount: ${amount}, Location: {location}")
        print(f"  Risk Score: {risk_score:.2f}, Is Fraud: {is_fraud}")
        
        return {
            'risk_score': risk_score,
            'is_fraud': is_fraud,
            'processed_at': time.time()
        }
    
    def process_alert(self, alert):
        """Process an alert message"""
        print(f"ALERT: {alert.get('alert', {}).get('message')}")
        print(f"  Severity: {alert.get('alert', {}).get('severity')}")
    
    def consume_messages(self):
        """Main consumption loop"""
        print("Starting consumer...")
        
        for message in self.consumer:
            if not self.is_running:
                break
            
            try:
                topic = message.topic
                value = message.value
                key = message.key
                
                self.message_count += 1
                print(f"\n[{self.message_count}] Received from {topic}: key={key}")
                
                if topic == TOPIC_TRANSACTIONS:
                    self.process_transaction(value)
                elif topic == TOPIC_ALERTS:
                    self.process_alert(value)
                    
            except Exception as e:
                print(f"Error processing message: {e}")
    
    def start(self):
        """Start consumer in background thread"""
        if not self.consumer:
            print("Consumer not initialized")
            return
        
        if self.is_running:
            print("Consumer already running")
            return
        
        self.is_running = True
        self.consumer_thread = threading.Thread(target=self.consume_messages, daemon=True)
        self.consumer_thread.start()
        print("Consumer started")
    
    def stop(self):
        """Stop consumer"""
        self.is_running = False
        if self.consumer:
            self.consumer.close()
        print("Consumer stopped")
    
    def get_stats(self):
        """Get consumer statistics"""
        return {
            'is_running': self.is_running,
            'message_count': self.message_count,
            'subscription': list(self.consumer.subscription()) if self.consumer else []
        }


if __name__ == "__main__":
    # Test the consumer
    consumer = TransactionConsumer()
    consumer.start()
    
    try:
        # Keep running for 60 seconds
        time.sleep(60)
    except KeyboardInterrupt:
        print("\nStopping...")
    finally:
        consumer.stop()