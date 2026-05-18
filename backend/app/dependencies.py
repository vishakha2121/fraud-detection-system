"""
Dependency Injection for FastAPI
"""

from typing import Generator, Optional
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
import redis
from kafka import KafkaProducer, KafkaConsumer
import json
import logging

from .config import settings
from .utils.database import SessionLocal
from .utils.redis_client import RedisClient
from .utils.logger import setup_logger

logger = setup_logger(__name__)

# Security
security = HTTPBearer()

# Global connections
_redis_client = None
_kafka_producer = None
_kafka_consumer = None

def get_db() -> Generator:
    """
    Get database session dependency
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def get_redis() -> redis.Redis:
    """
    Get Redis client dependency
    """
    global _redis_client
    if _redis_client is None:
        _redis_client = RedisClient.get_client()
    return _redis_client

def get_kafka_producer() -> KafkaProducer:
    """
    Get Kafka producer dependency
    """
    global _kafka_producer
    if _kafka_producer is None:
        try:
            _kafka_producer = KafkaProducer(
                bootstrap_servers=settings.KAFKA_BOOTSTRAP_SERVERS,
                value_serializer=lambda v: json.dumps(v).encode('utf-8'),
                key_serializer=lambda k: k.encode('utf-8') if k else None,
                acks='all',
                retries=3,
                compression_type='gzip'
            )
            logger.info("Kafka producer connected")
        except Exception as e:
            logger.error(f"Failed to connect Kafka producer: {e}")
            _kafka_producer = None
    return _kafka_producer

def get_kafka_consumer() -> KafkaConsumer:
    """
    Get Kafka consumer dependency
    """
    global _kafka_consumer
    if _kafka_consumer is None:
        try:
            _kafka_consumer = KafkaConsumer(
                settings.KAFKA_TOPIC_TRANSACTIONS,
                bootstrap_servers=settings.KAFKA_BOOTSTRAP_SERVERS,
                group_id=settings.KAFKA_CONSUMER_GROUP,
                value_deserializer=lambda v: json.loads(v.decode('utf-8')),
                auto_offset_reset='latest',
                enable_auto_commit=True,
                auto_commit_interval_ms=1000
            )
            logger.info("Kafka consumer connected")
        except Exception as e:
            logger.error(f"Failed to connect Kafka consumer: {e}")
            _kafka_consumer = None
    return _kafka_consumer

async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security)
) -> dict:
    """
    Get current authenticated user
    """
    api_key = credentials.credentials
    
    # For practice, simple API key validation
    if api_key != settings.SECRET_KEY:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    return {"user_id": "practice_user", "role": "admin"}

def get_optional_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security)
) -> Optional[dict]:
    """
    Optional user authentication
    """
    if credentials and credentials.credentials == settings.SECRET_KEY:
        return {"user_id": "practice_user", "role": "admin"}
    return None

def get_cache_key(prefix: str, identifier: str) -> str:
    """
    Generate cache key for Redis
    """
    return f"fraud_detection:{prefix}:{identifier}"

def get_transaction_cache_key(transaction_id: str) -> str:
    """
    Get cache key for transaction
    """
    return get_cache_key("transaction", transaction_id)

def get_model_cache_key(model_name: str) -> str:
    """
    Get cache key for model predictions
    """
    return get_cache_key("model", model_name)

async def rate_limit_check(
    client_id: str,
    redis_client: redis.Redis = Depends(get_redis)
) -> bool:
    """
    Check rate limit for API calls
    """
    key = f"rate_limit:{client_id}"
    current = redis_client.get(key)
    
    if current is None:
        redis_client.setex(key, settings.RATE_LIMIT_PERIOD, 1)
        return True
    
    current_count = int(current)
    if current_count >= settings.RATE_LIMIT_REQUESTS:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Rate limit exceeded. Please try again later."
        )
    
    redis_client.incr(key)
    return True

def get_websocket_manager():
    """
    Get WebSocket connection manager
    """
    from .main import manager
    return manager

# Cleanup function for application shutdown
def cleanup_dependencies():
    """
    Cleanup all connections on shutdown
    """
    global _redis_client, _kafka_producer, _kafka_consumer
    
    if _redis_client:
        _redis_client.close()
        logger.info("Redis connection closed")
    
    if _kafka_producer:
        _kafka_producer.close()
        logger.info("Kafka producer closed")
    
    if _kafka_consumer:
        _kafka_consumer.close()
        logger.info("Kafka consumer closed")