class MetricSample:
    """Represents a metric sample processed by the adapter"""

    def __init__(self, labels, timestamp, value):
        self.labels = labels  # Dictionary of metric labels from Prometheus
        self.timestamp = timestamp  # Metric timestamp
        self.value = value  # Metric value

    @property
    def job(self):
        """Returns the job label, defaults to 'unknown'"""
        return self.labels.get('job', 'unknown')

    @property
    def name(self):
        """Returns the metric name (__name__ label)"""
        return self.labels.get('__name__', 'unknown')

    def get_labels_string(self, exclude=None):
        """
        Converts labels to a formatted string for Redis keys.
        Excludes metadata labels like name and job by default.
        """
        if exclude is None:
            exclude = ['__name__', 'job']

        # Sort labels to ensure consistent Redis keys
        label_parts = []
        for k in sorted(self.labels.keys()):
            if k not in exclude:
                v = self.labels[k]
                label_parts.append(f"{k}={v}")

        return '_'.join(label_parts)
