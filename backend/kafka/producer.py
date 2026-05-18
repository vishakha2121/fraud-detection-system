"""
Kafka Producer - Standalone producer for sending messages
"""

import json
import time
import uuid
import random
from datetime import datetime
from kafka import KafkaProducer
from kafka.errors import KafkaError

# Kafka configuration
KAFKA_BOOTSTRAP_SERVERS = 'localhost:9092'
TOPIC_TRANSACTIONS = 'transactions'
TOPIC_ALERTS = 'alerts'

class TransactionProducer:
    """Producer for sending transaction data"""
    
    def __init__(self):
        self.producer = None
        self.initialize()
    
    def initialize(self):
        """Initialize Kafka producer"""
        try:
            self.producer = KafkaProducer(
                bootstrap_servers=KAFKA_BOOTSTRAP_SERVERS,
                value_serializer=lambda v: json.dumps(v).encode('utf-8'),
                key_serializer=lambda k: k.encode('utf-8') if k else None,
                acks='all',
                retries=3,
                compression_type='gzip'
            )
            print("Kafka producer initialized")
        except Exception as e:
            print(f"Error initializing producer: {e}")
            self.producer = None
    
    def send_transaction(self, transaction_data):
        """Send a single transaction"""
        if not self.producer:
            print("Producer not initialized")
            return False
        
        try:
            # Add metadata
            message = {
                'transaction': transaction_data,
                'timestamp': datetime.now().isoformat(),
                'message_id': str(uuid.uuid4())
            }
            
            key = transaction_data.get('transaction_id', str(uuid.uuid4()))
            future = self.producer.send(
                TOPIC_TRANSACTIONS,
                key=key,
                value=message
            )
            
            # Wait for confirmation
            record_metadata = future.get(timeout=10)
            print(f"Message sent: topic={record_metadata.topic}, "
                  f"partition={record_metadata.partition}, offset={record_metadata.offset}")
            return True
            
        except KafkaError as e:
            print(f"Kafka error: {e}")
            return False
        except Exception as e:
            print(f"Error: {e}")
            return False
    
    def send_batch_transactions(self, transactions):
        """Send multiple transactions"""
        success_count = 0
        for transaction in transactions:
            if self.send_transaction(transaction):
                success_count += 1
            time.sleep(0.1)  # Small delay between sends
        
        print(f"Sent {success_count}/{len(transactions)} transactions")
        return success_count
    
    def send_alert(self, alert_data):
        """Send an alert"""
        if not self.producer:
            return False
        
        try:
            message = {
                'alert': alert_data,
                'timestamp': datetime.now().isoformat(),
                'message_id': str(uuid.uuid4())
            }
            
            key = alert_data.get('alert_id', str(uuid.uuid4()))
            future = self.producer.send(
                TOPIC_ALERTS,
                key=key,
                value=message
            )
            
            future.get(timeout=10)
            print(f"Alert sent: {alert_data.get('alert_id')}")
            return True
            
        except Exception as e:
            print(f"Error sending alert: {e}")
            return False
    
    def close(self):
        """Close producer"""
        if self.producer:
            self.producer.flush()
            self.producer.close()
            print("Producer closed")


def generate_sample_transaction():
    """Generate a sample transaction for testing"""
    transaction_types = ['online', 'in_store', 'atm', 'wire_transfer']
    locations = ['New York, USA', 'London, UK', 'Tokyo, Japan', 'Nigeria', 'Russia']
    
    return {
        'transaction_id': str(uuid.uuid4()),
        'amount': round(random.uniform(10, 10000), 2),
        'transaction_type': random.choice(transaction_types),
        'location': random.choice(locations),
        'device_id': f"device_{random.randint(1000, 9999)}",
        'ip_address': f"192.168.{random.randint(1, 255)}.{random.randint(1, 255)}",
        'user_id': f"user_{random.randint(1, 100)}",
        'timestamp': datetime.now().isoformat()
    }


if __name__ == "__main__":
    # Test the producer
    producer = TransactionProducer()
    
    # Send sample transaction
    sample = generate_sample_transaction()
    producer.send_transaction(sample)
    
    # Send batch
    batch = [generate_sample_transaction() for _ in range(5)]
    producer.send_batch_transactions(batch)
    
    producer.close()