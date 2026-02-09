import logging
from config import Config


def setup_logging():
    """Configures logging settings for the application"""
    logging.basicConfig(
        level=getattr(logging, Config.LOG_LEVEL),  # Set logging level from configuration
        format=Config.LOG_FORMAT  # Set logging format from configuration
    )
    return logging.getLogger("prometheus-redis-adapter")  # Return a named logger instance
