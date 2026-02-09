import redis
import json
import logging
from config import Config

logger = logging.getLogger("prometheus-redis-adapter")

class RedisAdapter:
    """Handles Redis database operations for metric storage"""

    def __init__(self):
        # Initialize Redis client using settings from config.py
        self.client = redis.Redis(
            host=Config.REDIS_HOST,
            port=Config.REDIS_PORT,
            decode_responses=True # Optional: helps with debugging
        )
        self.prefix = Config.REDIS_PREFIX
        self.ttl = Config.REDIS_TTL

    def store_metric(self, metric):
        """
        Stores a metric sample in Redis with a structured key
        """
        # Base key: prefix + job + metric_name
        key_parts = [self.prefix.rstrip(':'), metric.job, metric.name]

        # Add hardware-specific identifiers to the key if present
        # This allows separating metrics by GPU index or specific device
        if 'gpu' in metric.labels:
            key_parts.append(f"gpu{metric.labels['gpu']}")
        elif 'device' in metric.labels:
            key_parts.append(metric.labels['device'])

        # Append timestamp to ensure uniqueness within the TSDB-like structure
        key_parts.append(str(metric.timestamp))

        # Join parts with colon for standard Redis hierarchy
        key = ":".join(key_parts)

        # Prepare the value payload
        # Storing both value and timestamp for easier post-processing
        payload = json.dumps({
            "value": metric.value,
            "timestamp": metric.timestamp
        })

        # Store in Redis with the configured TTL
        try:
            self.client.set(key, payload, ex=self.ttl)
            return key
        except Exception as e:
            logger.error(f"Failed to store metric in Redis: {e}")
            raise

    def check_connection(self):
        """Checks if the Redis server is reachable"""
        return self.client.ping()
