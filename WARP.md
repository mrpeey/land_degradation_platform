# WARP.md

This file provides guidance to WARP (warp.dev) when working with code in this repository.

Project overview
- Language/runtime: Python
- Purpose: Geospatial data platform integrating GCS, Earth Engine, Sentinel Hub, PostGIS, an MQTT client, a small TensorFlow model, and a Flask API to score soil health.
- Key paths:
  - src/terra_genesis/: core package (api, db, earth_engine, gcs, model, mqtt_client, sentinel)
  - scripts/train_model.py: example model training entrypoint
  - requirements.txt: Python dependencies
  - README.md: setup instructions and environment variables

Commands (Windows PowerShell)
- Create and activate a virtual environment, then install dependencies:
```bash path=null start=null
python -m venv .venv
.\\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Commands (macOS/Linux bash)
- Create and activate a virtual environment, then install dependencies:
```bash path=null start=null
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

- Run the Flask API (loads .env automatically if present via python-dotenv):
```bash path=null start=null
python -m src.terra_genesis.api
```
Defaults: FLASK_HOST=0.0.0.0, FLASK_PORT=5000 (can be overridden by env vars).

- API model loading behavior:
  - On startup, the API tries to load a saved model from models/model.keras (override with MODEL_PATH).
  - Optionally, set MODEL_GCS_BUCKET and MODEL_GCS_BLOB to download the model to MODEL_PATH if not present locally (uses GOOGLE_APPLICATION_CREDENTIALS/GCP_PROJECT).
  - If loading fails or the file is missing, it trains a small dummy model in-memory instead.

- Example request to the API (JSON body):
```bash path=null start=null
curl -X POST http://localhost:5000/api/soil-health -H "Content-Type: application/json" -d '{"moisture": 0.4, "pH": 6.8, "organic_matter": 4.1}'
```

- Error handling: invalid/missing fields return HTTP 400 with a JSON error message.

- Train the TensorFlow model (saves to models/model.keras):
```bash path=null start=null
python scripts/train_model.py
```

- API model loading behavior:
  - On startup, the API tries to load a saved model from models/model.keras (override with MODEL_PATH).
  - Optionally, set MODEL_GCS_BUCKET and MODEL_GCS_BLOB to download the model to MODEL_PATH if not present locally (uses GOOGLE_APPLICATION_CREDENTIALS/GCP_PROJECT).
  - If loading fails or the file is missing, it trains a small dummy model in-memory instead.

- Run the MQTT client loop (blocking):
```bash path=null start=null
python -c "from src.terra_genesis.mqtt_client import run_blocking_loop; run_blocking_loop()"
```

- Google Earth Engine authentication (one-time, per environment):
```bash path=null start=null
eecli authenticate
```
Alternatively, configure a service account so ee.Initialize() succeeds non-interactively.

Utility examples
- Upload a local file to Google Cloud Storage (requires GOOGLE_APPLICATION_CREDENTIALS/GCP_PROJECT):
```bash path=null start=null
python -c "from src.terra_genesis.gcs import upload_to_gcs; upload_to_gcs('<bucket_name>', 'local/path/file.txt', 'path/in/bucket/file.txt')"
```

- Request a Sentinel-2 image to a local folder (requires SH_INSTANCE_ID/SH_CLIENT_ID/SH_CLIENT_SECRET):
```bash path=null start=null
python -c "from src.terra_genesis.sentinel import request_sentinel2_rgb; request_sentinel2_rgb('data', (-122.45, 37.74, -122.35, 37.84))"
```

- Fetch a model file from GCS to the local cache path:
```bash path=null start=null
# Using env vars
$env:MODEL_GCS_BUCKET = "your-bucket"; $env:MODEL_GCS_BLOB = "models/model.keras"; python scripts/fetch_model.py
# Or with CLI args
python scripts/fetch_model.py --bucket your-bucket --blob models/model.keras --dest models/model.keras
```

Testing
- Run all tests (PowerShell or bash):
```bash path=null start=null
pytest -q
```

- Run a single test file:
```bash path=null start=null
pytest tests/test_api.py -q
```

- Run a single test case:
```bash path=null start=null
pytest tests/test_api.py::test_soil_health_success -q
```

Notes:
- Tests set EPOCHS=1 by default to keep execution fast during import-time model training.

Linting/formatting
- PowerShell helpers:
```bash path=null start=null
./scripts/lint.ps1 -Check   # ruff + black --check
./scripts/format.ps1        # black .
```
- Bash equivalents:
```bash path=null start=null
ruff check .
black --check .
black .
```

Optional task runner (just)
- If you have just installed, you can use the justfile in the repo root:
```bash path=null start=null
just setup
just api
just train
just fetch-model
just test
just test-file tests/test_api.py
just lint
just format
just validate-env
just pre-commit-install
just pre-commit-run
just typecheck
```

Makefile (optional)
- For environments with make available:
```bash path=null start=null
make setup
make api
make train
make fetch-model
make test
make lint
make format
make validate-env
make typecheck
# Docker
make docker-build
make docker-run
```

Docker (local)
- Build and run the API container (bash or PowerShell):
```bash path=null start=null
# Using just
just docker-build
just docker-run

# Or using Docker directly
docker build -t terra-genesis-api:local .
docker run --rm -p 5000:5000 --env-file .env terra-genesis-api:local
```

Health endpoint
- API exposes GET /health, returning JSON: { "status": "ok", "model_source": "keras|simple_weights|dummy_trained" }.

Model artifact verification (optional)
- To verify downloads/loads, set:
  - MODEL_SHA256 for the Keras model at MODEL_PATH
  - MODEL_FALLBACK_SHA256 for the fallback weights at FALLBACK_WEIGHTS_PATH
- On mismatch, the file is ignored and the API falls back to other sources.
- For GCS sources, you can also set MODEL_FALLBACK_GCS_BLOB (with MODEL_GCS_BUCKET) to pull fallback weights.

CI notes
- The GitHub Actions workflow runs on Windows, Ubuntu, and macOS. It caches pip, runs ruff, black --check, pre-commit (official action), mypy, and pytest.

- pre-commit.ci is configured (via .pre-commit-ci.yaml) to auto-fix PRs and perform weekly autoupdates.

Dev Container (optional)
- A VS Code devcontainer is provided. To use it, open this folder in VS Code and "Reopen in Container" (requires Docker + Dev Containers extension). The container uses Python 3.11 and installs project and dev dependencies on create.

Environment and secrets
- The application reads configuration from environment variables; see README.md for the full list (GOOGLE_APPLICATIONS_CREDENTIALS, GCP_PROJECT, DB_*, SH_*, MQTT_*).
- api.py calls load_dotenv(), so creating a .env file in the repo root is supported. Do not print or commit secret values.

Logging and model versioning
- LOG_LEVEL controls API logging level (default INFO).
- MODEL_VERSION can set default GCS blob paths when MODEL_GCS_BLOB or MODEL_FALLBACK_GCS_BLOB are not explicitly set:
  - models/{MODEL_VERSION}/model.keras
  - models/{MODEL_VERSION}/model_fallback_weights.npz

High-level architecture
- API layer (src/terra_genesis/api.py)
  - Flask app exposes POST /api/soil-health. On startup, it trains a small in-memory model (train_dummy_model) and uses it to score incoming feature vectors [moisture, pH, organic_matter].
  - The model is currently created at process start; the API does not load a saved model from disk.

- Model (src/terra_genesis/model.py)
  - Keras sequential model with small dense layers; utilities to build, train a dummy dataset, and predict.
  - scripts/train_model.py trains on a small sample and writes models/model.keras; this artifact is not yet consumed by the API.

- Data providers
  - Google Cloud Storage (src/terra_genesis/gcs.py): simple helper to upload files using GOOGLE_APPLICATION_CREDENTIALS/GCP_PROJECT.
  - Google Earth Engine (src/terra_genesis/earth_engine.py): initialization wrapper and an NDVI example over a given AOI.
  - Sentinel Hub (src/terra_genesis/sentinel.py): helper to fetch an RGB image via SHConfig using SH_INSTANCE_ID/SH_CLIENT_ID/SH_CLIENT_SECRET.

- Persistence (src/terra_genesis/db.py)
  - PostGIS connection via psycopg2 using DB_* env vars and a helper to insert WKT geometry + JSONB properties into a land_data table.

- Ingestion (src/terra_genesis/mqtt_client.py)
  - Paho MQTT client subscribing to MQTT_TOPIC (default lorawan/sensors/soil); currently logs messages and provides a placeholder for forwarding to storage or inference.

Operational notes
- Side effects: GCS uploads, Earth Engine/Sentinel API calls, PostGIS writes, MQTT network IO, and model training/inference.
- Local development typically involves: provisioning env vars (.env), ensuring Earth Engine auth, and (optionally) running a local PostGIS instance.
- Windows PowerShell is the primary shell in this environment; use Activate.ps1 for venv activation.

Environment validation
- Check required env vars (non-destructive):
```bash path=null start=null
python scripts/validate_env.py
```

PostGIS bootstrap
- Apply the bootstrap SQL to create the land_data table and spatial index:
```bash path=null start=null
psql "host=${env:DB_HOST} port=${env:DB_PORT} dbname=${env:DB_NAME} user=${env:DB_USER}" -f sql/bootstrap_postgis.sql
```
- bash alternative:
```bash path=null start=null
psql "host=$DB_HOST port=$DB_PORT dbname=$DB_NAME user=$DB_USER" -f sql/bootstrap_postgis.sql
```
- If your setup requires a password, ensure it’s provided securely (e.g., PGPASSWORD env var or .pgpass).
