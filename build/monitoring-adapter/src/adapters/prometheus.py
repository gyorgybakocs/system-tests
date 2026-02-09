import snappy
from prometheus_remote_writer.proto import remote_pb2
from models.metric import MetricSample


class PrometheusAdapter:
    """Handles Prometheus data processing"""

    @staticmethod
    def parse_write_request(data):
        """
        Decodes Prometheus remote write format
        """
        try:
            # Decompress Snappy-encoded data
            decompressed = snappy.decompress(data)

            # Decode Protobuf message using official definitions
            write_request = remote_pb2.WriteRequest()
            write_request.ParseFromString(decompressed)

            samples = []

            # Process time series data
            for ts in write_request.timeseries:
                # Extract labels
                labels = {}
                for label in ts.labels:
                    labels[label.name] = label.value

                # Extract metric samples
                for sample in ts.samples:
                    samples.append(MetricSample(labels, sample.timestamp, sample.value))

            return samples
        except Exception as e:
            print(f"Error parsing remote write request: {e}")
            return []
