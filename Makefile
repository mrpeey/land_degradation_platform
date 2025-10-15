# Convenience Makefile (optional). Requires `make`.

.PHONY: setup api train fetch-model test test-file lint format validate-env typecheck pre-commit-install pre-commit-run

setup:
	python -m pip install -r requirements.txt

api:
	python -m src.terra_genesis.api

train:
	python scripts/train_model.py

fetch-model:
	python scripts/fetch_model.py

test:
	pytest -q

test-file:
	pytest $(file) -q

lint:
	ruff check .
	black --check .

format:
	black .

validate-env:
	python scripts/validate_env.py

typecheck:
	mypy src

pre-commit-install:
	pre-commit install

pre-commit-run:
	pre-commit run --all-files
