SHELL := /bin/bash
PY := python
VENV := .venv
PIP := $(VENV)/bin/pip
PYTHON := $(VENV)/bin/python
RUFF := $(VENV)/bin/ruff
PYTEST := $(VENV)/bin/pytest

.PHONY: help venv install run test lint format clean

help:
	@echo "Targets:"
	@echo "  make venv     - create virtual environment"
	@echo "  make install  - install dependencies"
	@echo "  make run      - run CLI (requires ARGS=...)"
	@echo "  make test     - run tests"
	@echo "  make lint     - ruff lint"
	@echo "  make format   - ruff format"
	@echo "  make clean    - remove venv"

venv:
	$(PY) -m venv $(VENV)

install: venv
	$(PIP) install -U pip
	$(PIP) install -r requirements.txt

# Usage example:
# make run ARGS="--region de --exe sample_files/sample.exe --word sample_files/sample.docx --pdf sample_files/sample.pdf --outdir reports"
run:
	@if [ -z "$(ARGS)" ]; then \
		echo "Missing ARGS. Example:"; \
		echo '  make run ARGS="--region de --exe sample_files/sample.exe --word sample_files/sample.docx --pdf sample_files/sample.pdf --outdir reports"'; \
		exit 2; \
	fi
	PYTHONPATH=src $(PYTHON) -m intelix_assignment.cli $(ARGS)

test:
	PYTHONPATH=src $(PYTEST) -q

lint:
	$(RUFF) check src tests

format:
	$(RUFF) format src tests

clean:
	rm -rf $(VENV)
