ARG ORIGINAL_PROMETHEUS_REDIS_ADAPTER_IMAGE
FROM ${ORIGINAL_PROMETHEUS_REDIS_ADAPTER_IMAGE}

# Add ARG for the port
ARG PROMETHEUS_REDIS_ADAPTER_PORT=9201

WORKDIR /app

# 1. Install pip-tools for dependency management
RUN pip install --no-cache-dir pip-tools

# 2. Copy dependency definitions from the adapter directory
COPY monitoring-adapter/requirements/ ./

# 3. Conditional Compilation Logic
# If requirements.txt is missing generate it from .in
RUN if [ ! -s ./requirements.txt ]; then \
        echo "⚠️  requirements.txt not found. Locking dependencies via pip-compile..."; \
        pip-compile --output-file=./requirements.txt ./requirements.in; \
    else \
        echo "✅ Found existing requirements.txt. Using locked versions."; \
    fi

# 4. Install final dependencies
RUN pip install --no-cache-dir -r requirements.txt

# 5. Copy application source code
COPY monitoring-adapter/src/ ./

EXPOSE ${PROMETHEUS_REDIS_ADAPTER_PORT}

CMD ["python", "app.py"]