"""
Redis Client Utility - Redis connection and caching
"""

import redis
import json
from typing import Optional, Any, Dict
from datetime import datetime, timedelta

from ..config import settings
from ..utils.logger import setup_logger

logger = setup_logger(__name__)

class RedisClient:
    """
    Redis client wrapper for caching
    """
    
    _instance = None
    _client = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        if self._client is None:
            self.connect()
    
    def connect(self):
        """
        Connect to Redis
        """
        try:
            self._client = redis.Redis(
                host=settings.REDIS_HOST,
                port=settings.REDIS_PORT,
                db=settings.REDIS_DB,
                decode_responses=True,
                socket_connect_timeout=5
            )
            # Test connection
            self._client.ping()
            logger.info(f"Connected to Redis at {settings.REDIS_HOST}:{settings.REDIS_PORT}")
        except Exception as e:
            logger.error(f"Failed to connect to Redis: {e}")
            self._client = None
    
    def get_client(self):
        """
        Get Redis client
        """
        if self._client is None:
            self.connect()
        return self._client
    
    def set(self, key: str, value: Any, ttl_seconds: Optional[int] = None) -> bool:
        """
        Set a value in Redis
        """
        try:
            client = self.get_client()
            if client is None:
                return False
            
            # Serialize value if not string
            if not isinstance(value, str):
                value = json.dumps(value)
            
            if ttl_seconds:
                client.setex(key, ttl_seconds, value)
            else:
                client.set(key, value)
            
            return True
        except Exception as e:
            logger.error(f"Error setting Redis key {key}: {e}")
            return False
    
    def get(self, key: str, deserialize: bool = True) -> Optional[Any]:
        """
        Get a value from Redis
        """
        try:
            client = self.get_client()
            if client is None:
                return None
            
            value = client.get(key)
            if value and deserialize:
                try:
                    return json.loads(value)
                except:
                    return value
            
            return value
        except Exception as e:
            logger.error(f"Error getting Redis key {key}: {e}")
            return None
    
    def delete(self, key: str) -> bool:
        """
        Delete a key from Redis
        """
        try:
            client = self.get_client()
            if client is None:
                return False
            
            client.delete(key)
            return True
        except Exception as e:
            logger.error(f"Error deleting Redis key {key}: {e}")
            return False
    
    def exists(self, key: str) -> bool:
        """
        Check if key exists in Redis
        """
        try:
            client = self.get_client()
            if client is None:
                return False
            
            return client.exists(key) > 0
        except Exception as e:
            logger.error(f"Error checking Redis key {key}: {e}")
            return False
    
    def increment(self, key: str, amount: int = 1) -> Optional[int]:
        """
        Increment a counter in Redis
        """
        try:
            client = self.get_client()
            if client is None:
                return None
            
            return client.incrby(key, amount)
        except Exception as e:
            logger.error(f"Error incrementing Redis key {key}: {e}")
            return None
    
    def expire(self, key: str, ttl_seconds: int) -> bool:
        """
        Set expiration on a key
        """
        try:
            client = self.get_client()
            if client is None:
                return False
            
            return client.expire(key, ttl_seconds)
        except Exception as e:
            logger.error(f"Error setting expiration for {key}: {e}")
            return False
    
    def lpush(self, key: str, value: Any) -> bool:
        """
        Push to left of list
        """
        try:
            client = self.get_client()
            if client is None:
                return False
            
            if not isinstance(value, str):
                value = json.dumps(value)
            
            client.lpush(key, value)
            return True
        except Exception as e:
            logger.error(f"Error pushing to Redis list {key}: {e}")
            return False
    
    def lrange(self, key: str, start: int = 0, end: int = -1, deserialize: bool = True) -> list:
        """
        Get range from list
        """
        try:
            client = self.get_client()
            if client is None:
                return []
            
            values = client.lrange(key, start, end)
            if deserialize:
                result = []
                for v in values:
                    try:
                        result.append(json.loads(v))
                    except:
                        result.append(v)
                return result
            
            return values
        except Exception as e:
            logger.error(f"Error getting range from Redis list {key}: {e}")
            return []
    
    def get_stats(self) -> Dict:
        """
        Get Redis statistics
        """
        try:
            client = self.get_client()
            if client is None:
                return {'connected': False}
            
            info = client.info()
            return {
                'connected': True,
                'redis_version': info.get('redis_version'),
                'used_memory': info.get('used_memory_human'),
                'total_connections': info.get('total_connections_received'),
                'total_commands': info.get('total_commands_processed'),
                'uptime_days': info.get('uptime_in_days'),
                'connected_clients': info.get('connected_clients')
            }
        except Exception as e:
            return {'connected': False, 'error': str(e)}
    
    def close(self):
        """
        Close Redis connection
        """
        if self._client:
            self._client.close()
            self._client = None
            logger.info("Redis connection closed")


# Global Redis client instance
redis_client = RedisClient()

def get_redis_client() -> RedisClient:
    """
    Get global Redis client
    """
    return redis_client