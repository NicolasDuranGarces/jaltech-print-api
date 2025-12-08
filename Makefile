# Makefile for Dos Tintos Printer API
# Run `make help` to see available commands

.PHONY: help install install-dev run test test-unit test-integration test-cov lint format typecheck security clean

# Default target
.DEFAULT_GOAL := help

# Colors for output
BLUE := \033[34m
GREEN := \033[32m
YELLOW := \033[33m
RED := \033[31m
NC := \033[0m # No Color

help: ## Show this help message
	@echo "$(BLUE)Dos Tintos Printer API$(NC)"
	@echo "$(YELLOW)Usage:$(NC) make [target]"
	@echo ""
	@echo "$(GREEN)Available targets:$(NC)"
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "  $(BLUE)%-20s$(NC) %s\n", $$1, $$2}'

# =============================================================================
# Installation
# =============================================================================

install: ## Install production dependencies
	pip install -r requirements.txt

install-dev: ## Install development dependencies
	pip install -r requirements.txt
	pip install -r requirements-dev.txt
	pre-commit install

# =============================================================================
# Running
# =============================================================================

run: ## Run the development server
	uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

run-prod: ## Run the production server
	uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4

# =============================================================================
# Testing
# =============================================================================

test: ## Run all tests
	pytest tests/ -v

test-unit: ## Run unit tests only
	pytest tests/unit/ -v

test-integration: ## Run integration tests only
	pytest tests/integration/ -v

test-cov: ## Run tests with coverage report
	pytest tests/ -v --cov=app --cov-report=html --cov-report=term-missing
	@echo "$(GREEN)Coverage report generated in htmlcov/index.html$(NC)"

test-cov-xml: ## Run tests with XML coverage (for CI)
	pytest tests/ -v --cov=app --cov-report=xml --cov-report=term-missing

test-fast: ## Run tests without slow markers
	pytest tests/ -v -m "not slow"

test-watch: ## Run tests in watch mode (requires pytest-watch)
	ptw tests/ -- -v

# =============================================================================
# Code Quality
# =============================================================================

lint: ## Run linter (ruff)
	ruff check app/ tests/

lint-fix: ## Run linter and fix issues
	ruff check app/ tests/ --fix

format: ## Format code (ruff)
	ruff format app/ tests/

format-check: ## Check code formatting
	ruff format --check app/ tests/

typecheck: ## Run type checker (mypy)
	mypy app/ --ignore-missing-imports

security: ## Run security scan (bandit)
	bandit -r app/ -c pyproject.toml

security-deps: ## Check dependencies for vulnerabilities
	@echo "$(YELLOW)Running Safety check...$(NC)"
	safety check || true
	@echo "$(YELLOW)Running pip-audit...$(NC)"
	pip-audit || true

complexity: ## Analyze code complexity
	@echo "$(YELLOW)Cyclomatic Complexity:$(NC)"
	radon cc app/ -a -nb
	@echo "$(YELLOW)Maintainability Index:$(NC)"
	radon mi app/ -nb

docs-coverage: ## Check documentation coverage (80% minimum)
	@echo "$(YELLOW)Checking documentation coverage...$(NC)"
	interrogate app/ -vv --fail-under 80 \
		--ignore-init-method \
		--ignore-init-module \
		--ignore-magic \
		--ignore-module \
		--ignore-private \
		--ignore-property-decorators \
		--ignore-semiprivate

docs-style: ## Check docstring style (PEP 257 / Google style)
	@echo "$(YELLOW)Checking docstring style...$(NC)"
	pydocstyle app/ --convention=google

# =============================================================================
# Pre-commit
# =============================================================================

pre-commit: ## Run pre-commit on all files
	pre-commit run --all-files

pre-commit-install: ## Install pre-commit hooks
	pre-commit install

pre-commit-update: ## Update pre-commit hooks
	pre-commit autoupdate

# =============================================================================
# All Quality Checks
# =============================================================================

benchmark: ## Run performance benchmarks
	pytest tests/ --benchmark-only --benchmark-autosave || echo "No benchmark tests found"

check: lint format-check typecheck security ## Run all quality checks

check-all: check security-deps complexity docs-coverage docs-style ## Run all checks including extras

ci: check test-cov-xml ## Run all CI checks

ci-full: check-all test-cov-xml ## Run complete CI pipeline locally

# =============================================================================
# Cleaning
# =============================================================================

clean: ## Clean up generated files
	rm -rf __pycache__
	rm -rf .pytest_cache
	rm -rf .mypy_cache
	rm -rf .ruff_cache
	rm -rf htmlcov
	rm -rf .coverage
	rm -rf coverage.xml
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete 2>/dev/null || true

clean-all: clean ## Clean everything including venv
	rm -rf venv

# =============================================================================
# Development Setup
# =============================================================================

venv: ## Create virtual environment
	python3 -m venv venv
	@echo "$(GREEN)Virtual environment created. Activate with:$(NC)"
	@echo "  source venv/bin/activate"

setup: venv ## Full development setup
	. venv/bin/activate && pip install --upgrade pip
	. venv/bin/activate && pip install -r requirements.txt
	. venv/bin/activate && pip install -r requirements-dev.txt
	. venv/bin/activate && pre-commit install
	@echo "$(GREEN)Development environment ready!$(NC)"

# =============================================================================
# Docker (future)
# =============================================================================

docker-build: ## Build Docker image
	docker build -t dostintos-printer-api .

docker-run: ## Run Docker container
	docker run -p 8000:8000 --device=/dev/bus/usb dostintos-printer-api

# =============================================================================
# Utilities
# =============================================================================

find-printer: ## Find USB printer IDs
	python find_printer.py

docs: ## Open API documentation
	@echo "$(BLUE)Opening API docs...$(NC)"
	@python -c "import webbrowser; webbrowser.open('http://localhost:8000/docs')"
