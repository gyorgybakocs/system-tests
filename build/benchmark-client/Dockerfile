ARG ORIGINAL_BENCHMARK_CLIENT_IMAGE
FROM ${ORIGINAL_BENCHMARK_CLIENT_IMAGE}

WORKDIR /app

# 1. Install pip-tools for dependency management
RUN pip install --no-cache-dir pip-tools

# 2. Copy dependency definitions
COPY benchmark-client/requirements/ ./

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
