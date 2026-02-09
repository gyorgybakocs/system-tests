from flask import Flask, request, Response
from utils.logging_utils import setup_logging
from adapters.prometheus import PrometheusAdapter
from adapters.redis_adapter import RedisAdapter
from filters.metric_filter import MetricFilter
from config import Config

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
    Prometheus remote write endpoint
    """
    try:
        # Read request data
        data = request.data

        # Decode data
        try:
            samples = PrometheusAdapter.parse_write_request(data)
        except Exception as e:
            logger.error(f"Error parsing write request: {e}")
            return Response(f"Error parsing request: {e}", status=400)

        # Count processed metrics
        total_samples = len(samples)
        stored_samples = 0

        # Store metrics in Redis
        for metric in samples:
            # Check if the metric should be stored
            print(f'!!!!!!!!!!!!!!!!!!!!! job: {metric.job} name: {metric.name}')
            if not metric_filter.should_store_metric(metric.job, metric.name):
                continue

            # Store metric in Redis
            key = redis_adapter.store_metric(metric)

            stored_samples += 1
            logger.debug(f"Stored {key} = {metric.value}")

        logger.debug(f"Processed {total_samples} samples, stored {stored_samples}")
        return Response(status=200)
    except Exception as e:
        logger.error(f"Error processing write request: {e}")
        return Response(str(e), status=500)


@app.route('/health', methods=['GET'])
def health():
    """
    Health check endpoint
    """
    try:
        redis_adapter.check_connection()
        return Response("OK", status=200)
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        return Response(str(e), status=500)


if __name__ == '__main__':
    logger.info("Starting Prometheus Redis Adapter")
    app.run(host=Config.SERVER_HOST, port=Config.SERVER_PORT)
