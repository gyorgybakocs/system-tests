SHELL := /bin/bash

DOCKERHUB_TOKEN := ''

ENV_FILE := .env
-include $(ENV_FILE)

.PHONY: stop-containers remove-containers remove-volumes remove-images prune-builders remove-networks clear \
docker-login \
build-yaml build-configs \
build-benchmark-client build-monitoring build-all \
push-all

CONTAINER_NAMES=${BENCHMARK_CLIENT_SERVICE} ${GRAFANA_SERVICE} ${PROMETHEUS_SERVICE} ${REDIS_SERVICE} ${PROMETHEUS_REDIS_ADAPTER_SERVICE}
MONITORING_NAMES=${GRAFANA_SERVICE} ${PROMETHEUS_SERVICE} ${REDIS_SERVICE}
VOLUME_NAMES=${BENCHMARK_CLIENT_SERVICE}-data
IMAGE_NAMES=${CUSTOM_BENCHMARK_CLIENT_IMAGE} ${CUSTOM_GRAFANA_IMAGE} ${CUSTOM_PROMETHEUS_IMAGE} ${CUSTOM_REDIS_IMAGE} ${CUSTOM_PROMETHEUS_REDIS_ADAPTER_IMAGE}

stop-containers:
	@echo "=========================================================================="
	@echo "========================= STOPPING ALL CONTAINERS ========================"
	@echo "=========================================================================="
	@docker stop $(CONTAINER_NAMES) 2>/dev/null || echo "[INFO] Some main containers are not running or already stopped"

remove-containers:
	@echo "=========================================================================="
	@echo "======================== REMOVING ALL CONTAINERS ========================="
	@echo "=========================================================================="
	@docker rm -f $(CONTAINER_NAMES) 2>/dev/null || echo "[INFO] Some main containers not found or already removed"

remove-volumes:
	@echo "=========================================================================="
	@echo "========================== REMOVING ALL VOLUMES =========================="
	@echo "=========================================================================="
	@docker volume rm $(VOLUME_NAMES) 2>/dev/null || echo "[INFO] Some volumes not found or already removed"

remove-images:
	@echo "=========================================================================="
	@echo "================ REMOVING ALL BUILT APPLICATION IMAGES ==================="
	@echo "=========================================================================="
	@docker rmi -f $(IMAGE_NAMES) 2>/dev/null || echo "[INFO] Some application images not found or already removed"

prune-builders:
	@echo "=========================================================================="
	@echo "========================== PRUNING ALL BUILDERS =========================="
	@echo "=========================================================================="
	@docker builder prune -a -f

remove-networks:
	@echo "=========================================================================="
	@echo "============================ REMOVING NETWORKS ==========================="
	@echo "=========================================================================="
	@docker network rm $(NETWORK_NAME) 2>/dev/null || echo "[INFO] Network not found or already removed"

	@echo "[SUCCESS] Environment cleared successfully"

# remove-volumes is NOT THERE -> if you remove volumes you can loose your data
clear: stop-containers remove-containers remove-images prune-builders remove-networks

docker-login:
	@echo "--- Logging in to Docker Hub ---"
	@# Using the Make variable directly. Ensure DOCKERHUB_TOKEN is in .env
	@echo $(DOCKERHUB_TOKEN) | docker login --username $(DOCKERHUB_USERNAME) --password-stdin

build-yaml:
	@echo "=========================================================================="
	@echo "========================== BUILDING YAML FILES ==========================="
	@echo "=========================================================================="
	@set -a; \
    	source .env; \
    	set +a; \
	envsubst < docker-compose-build-template.yaml > docker-compose-build.yaml
	@echo "--- Created yaml files ---"
	@test -f docker-compose-build.yaml && echo "docker-compose-build.yaml - File exists" || echo "docker-compos-ebuild.yaml - File does not exist"

# Extend the build-yaml or create a new config-gen target
build-configs:
	@echo "=========================================================================="
	@echo "========================= BUILDING CONFIG FILES =========================="
	@echo "=========================================================================="
	@set -a; source $(ENV_FILE); set +a; \
	envsubst < monitoring-grafana/grafana.ini.template > monitoring-grafana/grafana.ini; \
	envsubst < monitoring-grafana/provisioning/datasources/ds.yaml.template > monitoring-grafana/provisioning/datasources/ds.yaml; \
	envsubst < monitoring-prometheus/prometheus.yaml.template > monitoring-prometheus/prometheus.yaml; \
	echo "--- Created config files ---"
	@test -f monitoring-grafana/grafana.ini && echo "monitoring-grafana/grafana.ini - File exists" || echo "monitoring-grafana/grafana.ini - File does not exist"
	@test -f monitoring-grafana/provisioning/datasources/ds.yaml && echo "monitoring-grafana/provisioning/datasources/ds.yaml - File exists" || echo "monitoring-grafana/provisioning/datasources/ds.yaml - File does not exist"
	@test -f monitoring-prometheus/prometheus.yaml && echo "monitoring-prometheus/prometheus.yaml - File exists" || echo "monitoring-prometheus/prometheus.yaml - File does not exist"
	
build-benchmark-client: build-yaml
	@echo "=========================================================================="
	@echo "================= EXECUTING ACTION FOR BENCHMARK-CLIENT ${CUSTOM_BENCHMARK_CLIENT_IMAGE} =================="
	@echo "=========================================================================="
	@# 1. Execute the build
	@if docker compose --env-file $(ENV_FILE) -f docker-compose-build.yaml build benchmark-client; then \
	   echo "[SUCCESS] Build completed successfully."; \
	   \
	   echo "--- Syncing requirements.txt from image to host ---"; \
	   # 2. Create a temporary container from the image to access the filesystem \
	   CID=$$(docker create $(CUSTOM_BENCHMARK_CLIENT_IMAGE)); \
	   \
	   # 3. Copy requirements.txt from the container to the local host folder \
	   docker cp $$CID:/app/requirements.txt ./benchmark-client/requirements/requirements.txt; \
	   \
	   # 4. Remove the temporary container \
	   docker rm -v $$CID >/dev/null; \
	   \
	   echo "[SUCCESS] requirements.txt updated locally."; \
	else \
	   echo "[ERROR] Action for benchmark-client failed."; \
	   exit 1; \
	fi

build-prometheus-redis-adapter: build-yaml
	@echo "=========================================================================="
	@echo "=========== EXECUTING ACTION FOR PROMETHEUS-REDIS-ADAPTER ${CUSTOM_PROMETHEUS_REDIS_ADAPTER_IMAGE} ============"
	@echo "=========================================================================="
	@# 1. Execute the build
	@if docker compose --env-file $(ENV_FILE) -f docker-compose-build.yaml build monitoring-adapter; then \
	   echo "[SUCCESS] Build completed successfully."; \
	   \
	   echo "--- Syncing requirements.txt from image to host ---"; \
	   # 2. Create a temporary container from the image to access the filesystem \
	   CID=$$(docker create $(CUSTOM_PROMETHEUS_REDIS_ADAPTER_IMAGE)); \
	   \
	   # 3. Copy requirements.txt from the container to the local host folder \
	   docker cp $$CID:/app/requirements.txt ./monitoring-adapter/requirements/requirements.txt; \
	   \
	   # 4. Remove the temporary container \
	   docker rm -v $$CID >/dev/null; \
	   \
	   echo "[SUCCESS] requirements.txt updated locally."; \
	else \
	   echo "[ERROR] Action for monitoring-adapter failed."; \
	   exit 1; \
	fi

# Build all standard monitoring images using a loop
build-monitoring: build-configs build-prometheus-redis-adapter build-yaml
	@echo "=========================================================================="
	@echo "================= BUILDING MONITORING STACK IMAGES ======================="
	@echo "=========================================================================="
	@for service in $(MONITORING_NAMES); do \
		echo "--- Building image for service: $$service ---"; \
		docker compose --env-file $(ENV_FILE) -f docker-compose-build.yaml build $$service || exit 1; \
		echo "[SUCCESS] $$service image built."; \
	done

# The main build target that orchestrates everything
build-all: build-benchmark-client build-monitoring
	@echo "[DONE] All images have been built successfully."

push-all: docker-login
	@echo "=========================================================================="
	@echo "================= PUSHING ALL IMAGES TO DOCKER HUB ======================="
	@echo "=========================================================================="
	@# Loop through the list of images
	@for img in $(IMAGE_NAMES); do \
	    # Construct the full Hub path: repo/name:tag \
	    # Assuming 'img' is just the tag/name part like 'bgds-test-client-1.0.0' \
	    FULL_TARGET="$(DOCKERHUB_USERNAME)/$(DOCKERHUB_REPO_NAME):$$img"; \
	    \
	    echo "--- Processing: $$img ---"; \
	    echo " -> Retagging '$$img' to '$$FULL_TARGET'..."; \
	    docker tag $$img $$FULL_TARGET; \
	    \
	    echo " -> Pushing '$$FULL_TARGET'..."; \
	    if docker push $$FULL_TARGET; then \
	        echo "[SUCCESS] $$FULL_TARGET pushed successfully."; \
	    else \
	        echo "[ERROR] Failed to push $$FULL_TARGET"; \
	        exit 1; \
	    fi; \
	    echo "--------------------------------------------------"; \
	done
	@echo "[DONE] All images processed."
