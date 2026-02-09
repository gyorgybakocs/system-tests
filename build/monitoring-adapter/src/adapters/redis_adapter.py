import redis
from config import Config
import json


class RedisAdapter:
    """Handles Redis database operations"""

    def __init__(self):
        # Initialize Redis client with host and port from configuration
        self.client = redis.Redis(
            host=Config.REDIS_HOST,
            port=Config.REDIS_PORT
        )
        self.prefix = Config.REDIS_PREFIX  # Key prefix for Redis storage
        self.ttl = Config.REDIS_TTL  # Time-to-live for stored metrics

    def store_metric(self, metric):
        """
        Stores a metric sample in Redis
        """
        # Construct the Redis key using the metric's job and name
        key = f"{self.prefix}{metric.job}:{metric.name}"

        # Append GPU or device-specific labels if available
        if 'gpu' in metric.labels:
            key += f":{metric.labels['gpu']}"
        elif 'device' in metric.labels and 'nvidia' in metric.labels['device']:
            key += f":{metric.labels['device']}"

        # Append timestamp to the key to ensure uniqueness
        key += f":{metric.timestamp}"

        # Serialize metric data as JSON and store in Redis with expiration time
        value = json.dumps({"value": metric.value, "timestamp": metric.timestamp})
        self.client.set(key, value, ex=self.ttl)

        return key

    def check_connection(self):
        """
        Checks the Redis connection
        """
        return self.client.ping()
