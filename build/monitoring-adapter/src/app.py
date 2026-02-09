import os
from flask import Flask, request, Response
from utils.logging_utils import setup_logging
from adapters.prometheus import PrometheusAdapter
from adapters.redis_adapter import RedisAdapter
from filters.metric_filter import MetricFilter

# Set up logging
logger = setup_logging()

# Initialize Flask application
app = Flask(__name__)

# Initialize components
redis_adapter = RedisAdapter()
metric_filter = MetricFilter()

@app.route('/write', methods=['POST'])
def write():
    """
    Prometheus remote write endpoint.
    Receives Snappy-compressed Protobuf data from Prometheus.
    """
    try:
        # Read raw request data
        data = request.data

        # Decode the Prometheus-specific format (Snappy/Protobuf)
        try:
            samples = PrometheusAdapter.parse_write_request(data)
        except Exception as e:
            logger.error(f"Error parsing write request: {e}")
            return Response(f"Error parsing request: {e}", status=400)

        total_samples = len(samples)
        stored_samples = 0

        # Process and store metrics
        for metric in samples:
            # Apply dynamic filtering rules
            if not metric_filter.should_store_metric(metric.job, metric.name):
                continue

            # Store metric in Redis for persistence
            key = redis_adapter.store_metric(metric)
            stored_samples += 1
            logger.debug(f"Stored {key} = {metric.value}")

        logger.info(f"Processed {total_samples} samples, stored {stored_samples}")
        return Response(status=200)
    except Exception as e:
        logger.error(f"Error processing write request: {e}")
        return Response(str(e), status=500)

@app.route('/health', methods=['GET'])
def health():
    """Health check for the adapter and Redis connection"""
    try:
        redis_adapter.check_connection()
        return Response("OK", status=200)
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        return Response(str(e), status=500)

if __name__ == '__main__':
    # Use the port defined in .env (via Dockerfile ENV)
    port = int(os.getenv("PROMETHEUS_REDIS_ADAPTER_PORT", 9201))
    logger.info(f"Starting Prometheus Redis Adapter on port {port}")
    app.run(host='0.0.0.0', port=port)