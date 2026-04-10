# Makefile for Merlin project

# Variables
VENV := .venv
PYTHON := $(VENV)/bin/python3
PIP := $(VENV)/bin/pip
APP_NAME := main.py

# Colors for help message
BLUE := \033[36m
RESET := \033[0m

.DEFAULT_GOAL := help

help: ## Show this help message
	@echo "Usage: make [target]"
	@echo ""
	@echo "Targets:"
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "  $(BLUE)%-15s$(RESET) %s\n", $$1, $$2}'

venv: ## Create virtual environment
	@test -x $(PIP) || (rm -rf $(VENV) && python3 -m venv $(VENV))

install: venv ## Install dependencies
	$(PIP) install -r requirements.txt


run: venv ## Run the application
	$(PYTHON) $(APP_NAME)

clean: ## Clean temporary files
	@echo "Cleaning up..."
	@rm -rf __pycache__
	@rm -rf .pytest_cache
	@rm -rf .coverage
	@rm -rf htmlcov
	@rm -rf dist
	@rm -rf build
	@rm -rf *.egg-info
	@find . -type d -name "__pycache__" -exec rm -rf {} +
	@find . -type f -name "*.pyc" -delete

lint: venv ## Lint code using flake8
	$(PYTHON) -m flake8 . || echo "flake8 not installed or linting failed"

.PHONY: help install run clean lint
