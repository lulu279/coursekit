.PHONY: install dev fetch test lint build demo clean

install:
	pip install -e .

dev:
	pip install -e ".[dev]"

fetch:
	python -m coursekit fetch

test:
	pytest -q

lint:
	ruff check .

build:
	python -m build

demo: fetch
	python scripts/build_examples.py

clean:
	rm -rf output _site dist build *.egg-info
	find . -name __pycache__ -type d -prune -exec rm -rf {} +