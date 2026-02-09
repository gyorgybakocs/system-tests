ARG ORIGINAL_REDIS_IMAGE
FROM ${ORIGINAL_REDIS_IMAGE}

ENV TZ=Europe/Amsterdam

# Enable AOF (Append Only File) for benchmark data persistence
CMD ["redis-server", "--appendonly", "yes"]
