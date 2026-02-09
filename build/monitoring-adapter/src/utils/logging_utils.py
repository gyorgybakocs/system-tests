import logging
from config import Config

def setup_logging():
    """Configures logging settings for the application"""
    # Configure global logging based on Config settings
    logging.basicConfig(
        level=getattr(logging, Config.LOG_LEVEL),  # INFO, DEBUG, stb.
        format=Config.LOG_FORMAT  # Az .env-ben is állítható formátum
    )
    
    # Return a named logger instance
    return logging.getLogger("prometheus-redis-adapter")
