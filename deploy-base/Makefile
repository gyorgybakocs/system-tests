SHELL := /bin/bash

DOCKERHUB_TOKEN := ''
FORCE := false

ENV_FILE := ../.env
-include $(ENV_FILE)

IMAGE_NAMES=${CUSTOM_BENCHMARK_CLIENT_IMAGE} \
${CUSTOM_GRAFANA_IMAGE} \
${CUSTOM_PROMETHEUS_IMAGE} \
${CUSTOM_REDIS_IMAGE} \
${CUSTOM_PROMETHEUS_REDIS_ADAPTER_IMAGE} \
${CUSTOM_LOKI_IMAGE} \
${CUSTOM_PROMTAIL_IMAGE}

# 0. Template to YAML - already provided
build-yaml:
	@echo "=========================================================================="
	@echo "========================== BUILDING YAML FILES ==========================="
	@echo "=========================================================================="
	@set -a; \
		source $(ENV_FILE); \
	set +a; \
	envsubst < docker-compose.yaml.template > docker-compose.yaml
	@echo "--- Created yaml files ---"
	@test -f docker-compose.yaml && echo "docker-compose.yaml - File exists" || echo "docker-compose.yaml - File does not exist"

# 1. Login to Docker Hub
docker-login:
	@echo "--- Logging in to Docker Hub ---"
	@echo $(DOCKERHUB_TOKEN) | docker login --username $(DOCKERHUB_USERNAME) --password-stdin

# 2. Check local images and pull from Hub if missing or FORCE is true
check-images: docker-login
	@echo "--- Checking local images ---"
	@for img in $(IMAGE_NAMES); do \
		if [[ "$(FORCE)" == "true" ]] || ! docker image inspect $$img >/dev/null 2>&1; then \
			echo "Image $$img missing or FORCE=true. Pulling $(DOCKERHUB_REPO_NAME):$$img from DockerHub..."; \
			docker pull $(DOCKERHUB_USERNAME)/$(DOCKERHUB_REPO_NAME):$$img; \
			docker tag $(DOCKERHUB_USERNAME)/$(DOCKERHUB_REPO_NAME):$$img $$img; \
		else \
			echo "Image $$img already exists locally."; \
		fi; \
	done

# 3. Deploy infrastructure using the generated YAML
upd: build-yaml check-images
	@echo "--- Starting Base Infrastructure ---"
	docker compose -f docker-compose.yaml up -d
	@echo "--- Infrastructure is up and running ---"

up: build-yaml check-images
	@echo "--- Starting Base Infrastructure with console logs ---"
	docker compose -f docker-compose.yaml up
	@echo "--- Infrastructure is up and running ---"

down:
	@echo "--- Stopping Infrastructure ---"
	docker compose -f docker-compose.yaml down
