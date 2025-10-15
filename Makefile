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

# Docker tasks
TAG ?= terra-genesis-api:local

docker-build:
	docker build -t $(TAG) .

docker-run:
	docker run --rm -p 5000:5000 --env-file .env $(TAG)

validate-env:
	python scripts/validate_env.py

typecheck:
	mypy src

pre-commit-install:
	pre-commit install

pre-commit-run:
	pre-commit run --all-files
