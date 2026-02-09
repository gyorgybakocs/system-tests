import re
import logging
from config import Config

logger = logging.getLogger("prometheus-redis-adapter")

class MetricFilter:
    """Handles metric filtering based on job names and metric patterns"""

    def __init__(self):
        # Load filtering rules from the configuration
        self.filters = Config.get_metrics_filters()
        logger.info(f"MetricFilter initialized with {len(self.filters)} rules")

    def should_store_metric(self, job, metric_name):
        """
        Checks if a metric should be stored based on the defined filters.
        Returns True if the metric matches any job-pattern pair.
        """
        for filter_config in self.filters:
            # Match the Prometheus job name
            if filter_config.get("job") == job:
                # Check metric patterns (regex supported)
                for metric_pattern in filter_config.get("metrics", []):
                    if re.match(metric_pattern, metric_name):
                        return True

        # Default to False if no rules match
        return False
