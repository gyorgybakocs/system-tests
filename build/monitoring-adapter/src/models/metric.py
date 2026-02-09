class MetricSample:
    """Represents a metric sample"""

    def __init__(self, labels, timestamp, value):
        self.labels = labels  # Dictionary of metric labels
        self.timestamp = timestamp  # Timestamp of the metric sample
        self.value = value  # Recorded value of the metric

    @property
    def job(self):
        """Returns the job label"""
        return self.labels.get('job', 'unknown')

    @property
    def name(self):
        """Returns the metric name"""
        return self.labels.get('__name__', 'unknown')

    def get_labels_string(self, exclude=None):
        """Converts labels to a formatted string, excluding specified keys"""
        if exclude is None:
            exclude = ['__name__', 'job']

        label_parts = []
        for k, v in self.labels.items():
            if k not in exclude:
                label_parts.append(f"{k}={v}")

        return '_'.join(label_parts)
