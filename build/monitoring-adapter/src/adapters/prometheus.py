import snappy
import logging
from prometheus_remote_writer.proto import remote_pb2
from models.metric import MetricSample

logger = logging.getLogger("prometheus-redis-adapter")

class PrometheusAdapter:
    """Handles decoding of Prometheus remote write data"""

    @staticmethod
    def parse_write_request(data):
        """
        Decodes Prometheus remote write format (Snappy-compressed Protobuf)
        """
        try:
            # Decompress Snappy-encoded data
            decompressed = snappy.decompress(data)

            # Decode Protobuf message
            write_request = remote_pb2.WriteRequest()
            write_request.ParseFromString(decompressed)

            samples = []

            # Process each time series in the request
            for ts in write_request.timeseries:
                # Extract all labels into a dictionary
                labels = {label.name: label.value for label in ts.labels}

                # Extract individual samples (timestamp and value)
                for sample in ts.samples:
                    samples.append(MetricSample(labels, sample.timestamp, sample.value))

            return samples
        except Exception as e:
            logger.error(f"Error parsing remote write request: {e}")
            return []
