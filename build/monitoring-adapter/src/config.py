import os
import json
import logging

class Config:
    # Redis connection settings - from .env
    REDIS_HOST = os.getenv("REDIS_HOST", "monitoring-redis")
    REDIS_PORT = int(os.getenv("REDIS_PORT", 6379))
    REDIS_PREFIX = os.getenv("REDIS_PREFIX", "prometheus:")
    REDIS_TTL = int(os.getenv("REDIS_TTL", 86400))

    # Adapter server settings - from .env
    SERVER_HOST = "0.0.0.0"
    SERVER_PORT = int(os.getenv("PROMETHEUS_REDIS_ADAPTER_PORT", 9201))

    # Metric filtering configuration
    # Default filter allows everything from benchmark-client
    DEFAULT_FILTER = '[{"job": "benchmark-client", "metrics": [".*"]}]'
    METRICS_FILTER_JSON = os.getenv("METRICS_FILTER", DEFAULT_FILTER)

    @classmethod
    def get_metrics_filters(cls):
        """
        Parses the metrics filter JSON configuration
        """
        try:
            return json.loads(cls.METRICS_FILTER_JSON)
        except (json.JSONDecodeError, TypeError):
            logging.error("Invalid metrics filter JSON, using default filter")
            return json.loads(cls.DEFAULT_FILTER)

    # Logging settings
    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
    LOG_FORMAT = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
