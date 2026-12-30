.PHONY: help lint template test validate clean

help:
	@echo "Available commands:"
	@echo "  make lint      - Lint YAML configs and Helm chart"
	@echo "  make template  - Render VictoriaMetrics Helm chart"
	@echo "  make test      - Run pytest validation suite"
	@echo "  make validate  - Run lint, template, and test checks"
	@echo "  make clean     - Remove Python cache artifacts"

lint:
	yamllint -d "{extends: relaxed, rules: {line-length: disable}}" docker-compose.yml vmagent-config.yml helm/victoria-metrics-cluster/Chart.yaml helm/victoria-metrics-cluster/values.yaml .github/workflows/ci.yml
	helm lint helm/victoria-metrics-cluster

template:
	helm template vm-cluster helm/victoria-metrics-cluster

test:
	pytest tests/test_validation.py -v

validate: lint test
	helm template vm-cluster helm/victoria-metrics-cluster > /dev/null

clean:
	find . -type f -name "*.pyc" -delete
	find . -type d -name "__pycache__" -exec rm -rf {} +
