<<<<<<< HEAD
# Terra Genesis Platform

A Python platform integrating geospatial data pipelines (Google Cloud Storage, Google Earth Engine, Sentinel Hub), PostGIS storage, an MQTT listener for LoRaWAN sensor data, a simple TensorFlow model, and a Flask API for soil health scoring.

## Features
- Upload artifacts to Google Cloud Storage
- Insert geospatial features into PostGIS
- Fetch NDVI imagery from Google Earth Engine
- Request Sentinel-2 data via Sentinel Hub
- Train a small TensorFlow model and serve predictions
- MQTT client for LoRaWAN sensor messages
- Flask API endpoint to score soil health

## Project layout
- src/terra_genesis/
  - gcs.py — Google Cloud Storage helpers
  - db.py — PostGIS connection and insert helpers
  - earth_engine.py — Earth Engine initialization and NDVI utilities
  - sentinel.py — Sentinel Hub request wrapper
  - model.py — TensorFlow model build/train/predict utilities
  - mqtt_client.py — MQTT subscriber for LoRaWAN gateway
  - api.py — Flask app exposing /api/soil-health
- scripts/train_model.py — example training script for the TensorFlow model

## Setup
1) Python environment
- Create a virtual environment (Windows PowerShell):
  python -m venv .venv
  .\.venv\Scripts\Activate.ps1

2) Install dependencies
  pip install -r requirements.txt

3) Configure secrets via environment variables
- Copy .env.template to .env and fill values, then (optionally) auto-load via python-dotenv or your shell profile.
- Never commit real secrets.

Important env vars (see .env.template):
- GOOGLE_APPLICATION_CREDENTIALS, GCP_PROJECT
- DB_NAME, DB_USER, DB_PASSWORD, DB_HOST, DB_PORT
- SH_INSTANCE_ID, SH_CLIENT_ID, SH_CLIENT_SECRET
- MQTT_BROKER, MQTT_PORT, MQTT_TOPIC

4) Google Earth Engine
- Authenticate once with the Earth Engine CLI or service account, then ee.Initialize() will succeed.
  eecli authenticate  # or set service account credentials

5) Running the API
  set -o allexport; source .env; set +o allexport  # or use Powershell equivalents
  python -m src.terra_genesis.api

6) Training the model
  python scripts/train_model.py
  # saves model under models/model.keras (ignored by git)

## Notes
- Keep secrets in environment variables. Do not print them or commit them.
- The MQTT client runs a blocking loop; run it as a separate process if needed.
=======
# land_degradation_platform
>>>>>>> origin/main
