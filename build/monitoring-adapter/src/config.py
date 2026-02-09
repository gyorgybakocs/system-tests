import os
import json
import logging


# Base configuration class
class Config:
    # Redis settings
    REDIS_HOST = os.getenv("REDIS_HOST", "redis")  # Redis hostname
    REDIS_PORT = int(os.getenv("REDIS_PORT", "6379"))  # Redis port
    REDIS_PREFIX = os.getenv("REDIS_PREFIX", "prometheus:")  # Key prefix for Redis storage
    REDIS_TTL = int(os.getenv("REDIS_TTL", "86400"))  # Time-to-live for stored metrics (24 hours)

    # Server settings
    SERVER_HOST = os.getenv("SERVER_HOST", "0.0.0.0")  # Server hostname
    SERVER_PORT = int(os.getenv("SERVER_PORT", "9201"))  # Server port

    # Metric filtering configuration (loaded from environment variable)
    METRICS_FILTER_JSON = os.getenv(
        "METRICS_FILTER", '[{"job": "node", "metrics": ["node_cpu_.*", "node_memory_.*"]}]'
    )

    @classmethod
    def get_metrics_filters(cls):
        """
        Parses the metrics filter JSON configuration
        """
        try:
            return json.loads(cls.METRICS_FILTER_JSON)
        except json.JSONDecodeError:
            logging.error("Invalid metrics filter JSON, using default")
            return [{"job": "node", "metrics": ["node_cpu_.*", "node_memory_.*"]}]

    # Logging settings
    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")  # Default log level
    LOG_FORMAT = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'  # Log format
