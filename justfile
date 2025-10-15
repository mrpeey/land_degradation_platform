# Common tasks for Terra Genesis Platform

setup:
    # Install dependencies into the current Python environment
    python -m pip install -r requirements.txt

api:
    # Run the Flask API
    python -m src.terra_genesis.api

train:
    # Train and save the Keras model
    python scripts/train_model.py

fetch-model:
    # Download model from GCS to MODEL_PATH (or models/model.keras)
    python scripts/fetch_model.py

test:
    # Run all tests
    pytest -q

# Run tests for a specific file: just test-file tests/test_api.py
test-file file:
    pytest {{file}} -q

lint:
    # Lint and check formatting
    ruff check .
    black --check .

format:
    # Apply formatting
    black .

# Docker tasks
# Build image: just docker-build (or: just docker-build tag=my-tag)
# Run container: just docker-run

set tag := "terra-genesis-api:local"

docker-build:
    docker build -t {{tag}} .

docker-run:
    docker run --rm -p 5000:5000 --env-file .env {{tag}}

validate-env:
    # Validate required environment variables
    python scripts/validate_env.py

pre-commit-install:
    # Install git hook
    pre-commit install

pre-commit-run:
    # Run hooks against all files
    pre-commit run --all-files

typecheck:
    # Static type checks
    mypy src
