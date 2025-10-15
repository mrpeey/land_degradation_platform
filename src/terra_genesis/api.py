import hashlib
import logging
import os
from typing import Any, Dict, Optional

from dotenv import load_dotenv
from flask import Flask, jsonify, request
from flask.typing import ResponseReturnValue

# Try to import Keras loader; if unavailable, allow fallback to dummy model
try:  # pragma: no cover
    from tensorflow.keras.models import load_model as keras_load_model
except Exception:  # pragma: no cover
    keras_load_model = None  # type: ignore

from .model import load_simple_model_from_weights, predict_soil_health, train_dummy_model

# Optional import: GCS helper may be unavailable in minimal envs
try:  # pragma: no cover
    from .gcs import download_from_gcs  # type: ignore
except Exception:  # pragma: no cover
    download_from_gcs = None  # type: ignore

# Load local .env if present (optional)
load_dotenv(override=False)

# Basic logging configuration
_LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO").upper()
logging.basicConfig(level=getattr(logging, _LOG_LEVEL, logging.INFO))
logger = logging.getLogger("terra_genesis.api")

app = Flask(__name__)

# Load a saved model if available; otherwise fall back to training a dummy model
_MODEL_PATH: str = os.getenv("MODEL_PATH", os.path.join("models", "model.keras"))
_GCS_BUCKET: Optional[str] = os.getenv("MODEL_GCS_BUCKET")
_GCS_BLOB: Optional[str] = os.getenv("MODEL_GCS_BLOB")
_FALLBACK_WEIGHTS_PATH: str = os.getenv(
    "FALLBACK_WEIGHTS_PATH", os.path.join("models", "model_fallback_weights.npz")
)
_FALLBACK_GCS_BLOB: Optional[str] = os.getenv("MODEL_FALLBACK_GCS_BLOB")

_EXPECTED_MODEL_SHA256: Optional[str] = os.getenv("MODEL_SHA256")
_EXPECTED_FALLBACK_SHA256: Optional[str] = os.getenv("MODEL_FALLBACK_SHA256")

# Optional versioning for default blob paths
_MODEL_VERSION: Optional[str] = os.getenv("MODEL_VERSION")
if _MODEL_VERSION:
    if not _GCS_BLOB:
        _GCS_BLOB = f"models/{_MODEL_VERSION}/model.keras"
    if not _FALLBACK_GCS_BLOB:
        _FALLBACK_GCS_BLOB = f"models/{_MODEL_VERSION}/model_fallback_weights.npz"

# If configured, download from GCS to local cache path when file is missing
if _GCS_BUCKET and _GCS_BLOB and not os.path.exists(_MODEL_PATH) and download_from_gcs is not None:
    try:
        download_from_gcs(_GCS_BUCKET, _GCS_BLOB, _MODEL_PATH)
    except Exception:
        # Proceed without failing hard; we'll fall back to training
        pass

# Optionally download fallback weights from GCS
if (
    _GCS_BUCKET
    and _FALLBACK_GCS_BLOB
    and not os.path.exists(_FALLBACK_WEIGHTS_PATH)
    and download_from_gcs is not None
):
    try:
        download_from_gcs(_GCS_BUCKET, _FALLBACK_GCS_BLOB, _FALLBACK_WEIGHTS_PATH)
    except Exception:
        pass


def _sha256_file(path: str) -> Optional[str]:
    try:
        h = hashlib.sha256()
        with open(path, "rb") as f:
            for chunk in iter(lambda: f.read(8192), b""):
                h.update(chunk)
        return h.hexdigest()
    except Exception:
        return None


# Validate checksums if provided
model_ok = os.path.exists(_MODEL_PATH)
if model_ok and _EXPECTED_MODEL_SHA256:
    digest = _sha256_file(_MODEL_PATH)
    model_ok = digest == _EXPECTED_MODEL_SHA256

fallback_ok = os.path.exists(_FALLBACK_WEIGHTS_PATH)
if fallback_ok and _EXPECTED_FALLBACK_SHA256:
    digest_fb = _sha256_file(_FALLBACK_WEIGHTS_PATH)
    fallback_ok = digest_fb == _EXPECTED_FALLBACK_SHA256

MODEL: Any
MODEL_SOURCE: str
if model_ok and keras_load_model is not None:
    try:
        MODEL = keras_load_model(_MODEL_PATH)
        MODEL_SOURCE = "keras"
        logger.info("Loaded Keras model from %s", _MODEL_PATH)
    except Exception:
        if fallback_ok:
            MODEL = load_simple_model_from_weights(_FALLBACK_WEIGHTS_PATH)
            MODEL_SOURCE = "simple_weights"
            logger.info("Loaded SimpleModel weights from %s", _FALLBACK_WEIGHTS_PATH)
        else:
            MODEL = train_dummy_model()
            MODEL_SOURCE = "dummy_trained"
            logger.warning("Falling back to training dummy model in-memory")
else:
    if fallback_ok:
        MODEL = load_simple_model_from_weights(_FALLBACK_WEIGHTS_PATH)
        MODEL_SOURCE = "simple_weights"
        logger.info("Loaded SimpleModel weights from %s", _FALLBACK_WEIGHTS_PATH)
    else:
        MODEL = train_dummy_model()
        MODEL_SOURCE = "dummy_trained"
        logger.warning("Falling back to training dummy model in-memory")


@app.route("/health", methods=["GET"])
def health() -> ResponseReturnValue:
    return jsonify(
        {
            "status": "ok",
            "model_source": MODEL_SOURCE,
            "version": _MODEL_VERSION,
        }
    )


@app.route("/api/soil-health", methods=["POST"])
def soil_health() -> ResponseReturnValue:
    try:
        data: Dict[str, Any] = request.get_json(force=True)
    except Exception:
        return jsonify({"error": "Invalid JSON body"}), 400

    required = ["moisture", "pH", "organic_matter"]
    missing = [k for k in required if k not in data]
    if missing:
        return jsonify({"error": f"Missing fields: {', '.join(missing)}"}), 400

    try:
        features = [float(data["moisture"]), float(data["pH"]), float(data["organic_matter"])]
    except Exception:
        return jsonify({"error": "Fields moisture, pH, and organic_matter must be numeric"}), 400

    score = predict_soil_health(MODEL, features)
    return jsonify({"soil_health_score": score})


def main() -> None:
    host = os.getenv("FLASK_HOST", "0.0.0.0")
    port = int(os.getenv("FLASK_PORT", 5000))
    app.run(host=host, port=port)


if __name__ == "__main__":
    main()
