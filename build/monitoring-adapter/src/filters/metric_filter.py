import re
from config import Config


class MetricFilter:
    """Handles metric filtering"""

    def __init__(self):
        # Load metric filter configurations from the Config
        self.filters = Config.get_metrics_filters()

    def should_store_metric(self, job, metric_name):
        """
        Checks if a metric should be stored based on the defined filters
        """
        for filter_config in self.filters:
            # Check if the job matches the filter
            if filter_config.get("job") == job:
                for metric_pattern in filter_config.get("metrics", []):
                    # Check if the metric name matches any defined pattern
                    if re.match(metric_pattern, metric_name):
                        return True

        # If no match is found, the metric should not be stored
        return False
