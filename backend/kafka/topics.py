"""
Kafka Topics - Topic configuration and management
"""

from kafka.admin import KafkaAdminClient, NewTopic
from kafka.errors import TopicAlreadyExistsError
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Topic configurations
TOPIC_TRANSACTIONS = 'transactions'
TOPIC_ALERTS = 'alerts'
TOPIC_RISK_SCORES = 'risk_scores'
TOPIC_DEAD_LETTER = 'dead_letter_transactions'

# Topic configurations
TOPIC_CONFIGS = {
    TOPIC_TRANSACTIONS: {
        'num_partitions': 3,
        'replication_factor': 1,
        'configs': {
            'retention.ms': 604800000,  # 7 days
            'cleanup.policy': 'delete',
            'compression.type': 'gzip'
        }
    },
    TOPIC_ALERTS: {
        'num_partitions': 2,
        'replication_factor': 1,
        'configs': {
            'retention.ms': 259200000,  # 3 days
            'cleanup.policy': 'delete'
        }
    },
    TOPIC_RISK_SCORES: {
        'num_partitions': 3,
        'replication_factor': 1,
        'configs': {
            'retention.ms': 604800000,  # 7 days
            'cleanup.policy': 'compact'
        }
    },
    TOPIC_DEAD_LETTER: {
        'num_partitions': 1,
        'replication_factor': 1,
        'configs': {
            'retention.ms': 2592000000,  # 30 days
            'cleanup.policy': 'delete'
        }
    }
}

class TopicManager:
    """Manage Kafka topics"""
    
    def __init__(self, bootstrap_servers='localhost:9092'):
        self.bootstrap_servers = bootstrap_servers
        self.admin_client = None
        self.connect()
    
    def connect(self):
        """Connect to Kafka admin client"""
        try:
            self.admin_client = KafkaAdminClient(
                bootstrap_servers=self.bootstrap_servers,
                client_id='fraud_detection_admin'
            )
            logger.info("Connected to Kafka admin client")
        except Exception as e:
            logger.error(f"Error connecting to Kafka: {e}")
            self.admin_client = None
    
    def create_topics(self):
        """Create all required topics"""
        if not self.admin_client:
            logger.error("Admin client not connected")
            return False
        
        topics_to_create = []
        for topic_name, config in TOPIC_CONFIGS.items():
            try:
                topic = NewTopic(
                    name=topic_name,
                    num_partitions=config['num_partitions'],
                    replication_factor=config['replication_factor'],
                    topic_configs=config.get('configs', {})
                )
                topics_to_create.append(topic)
                logger.info(f"Prepared topic: {topic_name}")
            except Exception as e:
                logger.error(f"Error preparing topic {topic_name}: {e}")
        
        if topics_to_create:
            try:
                self.admin_client.create_topics(new_topics=topics_to_create, validate_only=False)
                logger.info(f"Created {len(topics_to_create)} topics")
                return True
            except TopicAlreadyExistsError:
                logger.info("Topics already exist")
                return True
            except Exception as e:
                logger.error(f"Error creating topics: {e}")
                return False
        
        return False
    
    def list_topics(self):
        """List all topics"""
        if not self.admin_client:
            return []
        
        try:
            topics = self.admin_client.list_topics()
            logger.info(f"Found {len(topics)} topics")
            return topics
        except Exception as e:
            logger.error(f"Error listing topics: {e}")
            return []
    
    def delete_topics(self, topic_names):
        """Delete specified topics"""
        if not self.admin_client:
            return False
        
        try:
            self.admin_client.delete_topics(topics=topic_names)
            logger.info(f"Deleted topics: {topic_names}")
            return True
        except Exception as e:
            logger.error(f"Error deleting topics: {e}")
            return False
    
    def describe_topic(self, topic_name):
        """Describe a specific topic"""
        if not self.admin_client:
            return None
        
        try:
            topics = self.admin_client.describe_topics([topic_name])
            return topics
        except Exception as e:
            logger.error(f"Error describing topic {topic_name}: {e}")
            return None
    
    def topic_exists(self, topic_name):
        """Check if topic exists"""
        topics = self.list_topics()
        return topic_name in topics
    
    def get_topic_config(self, topic_name):
        """Get topic configuration"""
        if not self.admin_client:
            return None
        
        try:
            configs = self.admin_client.describe_configs([topic_name])
            return configs
        except Exception as e:
            logger.error(f"Error getting config for {topic_name}: {e}")
            return None
    
    def alter_topic_config(self, topic_name, configs):
        """Alter topic configuration"""
        if not self.admin_client:
            return False
        
        try:
            self.admin_client.alter_configs([(topic_name, configs)])
            logger.info(f"Updated config for {topic_name}")
            return True
        except Exception as e:
            logger.error(f"Error altering config for {topic_name}: {e}")
            return False
    
    def close(self):
        """Close admin client"""
        if self.admin_client:
            self.admin_client.close()
            logger.info("Admin client closed")


def initialize_topics():
    """Initialize all topics"""
    manager = TopicManager()
    result = manager.create_topics()
    manager.close()
    
    if result:
        logger.info("Topics initialized successfully")
    else:
        logger.error("Failed to initialize topics")
    
    return result


def get_topic_info():
    """Get information about all topics"""
    manager = TopicManager()
    topics = manager.list_topics()
    manager.close()
    
    info = {}
    for topic in topics:
        if topic in TOPIC_CONFIGS:
            info[topic] = TOPIC_CONFIGS[topic]
    
    return info


if __name__ == "__main__":
    # Run topic initialization
    print("Initializing Kafka topics...")
    if initialize_topics():
        print("Topics ready!")
        print("\nTopic configurations:")
        for topic, config in TOPIC_CONFIGS.items():
            print(f"  - {topic}: {config['num_partitions']} partitions")
    else:
        print("Failed to initialize topics. Make sure Kafka is running.")