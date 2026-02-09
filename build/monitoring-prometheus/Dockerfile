ARG ORIGINAL_PROMETHEUS_IMAGE
FROM ${ORIGINAL_PROMETHEUS_IMAGE}

USER root

# Copy the generated configuration from host
COPY monitoring-prometheus/prometheus.yaml /etc/prometheus/prometheus.yaml

# Create directories for dynamic project targets and TSDB data
RUN mkdir -p /etc/prometheus/projects /prometheus && \
    chown -R 65534:65534 /etc/prometheus /prometheus /etc/prometheus/projects

USER 65534

# Start Prometheus with lifecycle API enabled for config reloads
ENTRYPOINT [ "/bin/prometheus" ]
CMD [ "--config.file=/etc/prometheus/prometheus.yml", \
      "--storage.tsdb.path=/prometheus", \
      "--web.enable-lifecycle" ]
