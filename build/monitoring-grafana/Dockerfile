ARG ORIGINAL_GRAFANA_IMAGE
FROM ${ORIGINAL_GRAFANA_IMAGE}

USER root

# 1. Copy the main configuration file
COPY monitoring-grafana/grafana.ini /etc/grafana/grafana.ini
# 2. Copy the entire provisioning directory (datasources + dashboards providers)
# This includes the generated ds.yaml and the provider.yaml
COPY monitoring-grafana/provisioning/ /etc/grafana/provisioning/
# 3. Create mount point for dynamic dashboards and fix permissions
RUN mkdir -p /var/lib/grafana/dashboards && \
    chown -R 472:472 /etc/grafana /var/lib/grafana

USER 472
