.PHONY: help install install-dev clean test coverage lint format type-check security pre-commit build docker-build docker-run ros2-build

help: ## Show this help message
	@echo "Usage: make [target]"
	@echo ""
	@echo "Available targets:"
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  %-20s %s\n", $$1, $$2}'

install: ## Install runtime dependencies
	pip install -r requirements.txt

install-dev: install ## Install development dependencies
	pip install -r requirements-dev.txt
	pre-commit install

clean: ## Clean build artifacts and cache
	rm -rf build/ dist/ *.egg-info
	rm -rf .pytest_cache .mypy_cache .coverage htmlcov/
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete

test: ## Run unit tests
	pytest tests/ -v

coverage: ## Run tests with coverage report
	pytest tests/ -v --cov=mavlink_gps_bridge --cov-report=term --cov-report=html --cov-report=xml
	@echo "Coverage report generated in htmlcov/index.html"

lint: ## Run all linters
	@echo "Running black check..."
	black --check mavlink_gps_bridge tests
	@echo "Running isort check..."
	isort --check-only mavlink_gps_bridge tests
	@echo "Running flake8..."
	flake8 mavlink_gps_bridge tests

format: ## Format code with black and isort
	black mavlink_gps_bridge tests
	isort mavlink_gps_bridge tests

type-check: ## Run mypy type checking
	mypy mavlink_gps_bridge

security: ## Run security scanning with bandit
	bandit -r mavlink_gps_bridge -f json -o bandit-report.json

pre-commit: ## Run pre-commit hooks
	pre-commit run --all-files

build: clean ## Build Python package
	python -m build

docker-build: ## Build Docker image
	docker build -t mavlink-gps-bridge:latest .

docker-run: ## Run Docker container
	docker run --rm -it \
		--network host \
		--env ROS_DOMAIN_ID=$${ROS_DOMAIN_ID:-0} \
		mavlink-gps-bridge:latest

ros2-build: ## Build ROS2 package
	colcon build --packages-select mavlink_gps_bridge

ros2-test: ## Run ROS2 tests
	colcon test --packages-select mavlink_gps_bridge
	colcon test-result --verbose

watch: ## Watch for changes and run tests
	@echo "Watching for changes..."
	@while true; do \
		make test; \
		echo "Waiting for changes..."; \
		sleep 2; \
	done

ci: lint type-check security test ## Run all CI checks locally

all: clean install-dev lint type-check security test build ## Run full development workflow