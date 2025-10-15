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

app = Flask(__name__)

# Load a saved model if available; otherwise fall back to training a dummy model
_MODEL_PATH: str = os.getenv("MODEL_PATH", os.path.join("models", "model.keras"))
_GCS_BUCKET: Optional[str] = os.getenv("MODEL_GCS_BUCKET")
_GCS_BLOB: Optional[str] = os.getenv("MODEL_GCS_BLOB")
_FALLBACK_WEIGHTS_PATH: str = os.getenv(
    "FALLBACK_WEIGHTS_PATH", os.path.join("models", "model_fallback_weights.npz")
)
_FALLBACK_GCS_BLOB: Optional[str] = os.getenv("MODEL_FALLBACK_GCS_BLOB")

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

MODEL: Any
if os.path.exists(_MODEL_PATH) and keras_load_model is not None:
    try:
        MODEL = keras_load_model(_MODEL_PATH)
    except Exception:
        # Fall back to SimpleModel weights if available
        if os.path.exists(_FALLBACK_WEIGHTS_PATH):
            MODEL = load_simple_model_from_weights(_FALLBACK_WEIGHTS_PATH)
        else:
            MODEL = train_dummy_model()
else:
    # If no Keras model is available, try fallback weights, then train
    if os.path.exists(_FALLBACK_WEIGHTS_PATH):
        MODEL = load_simple_model_from_weights(_FALLBACK_WEIGHTS_PATH)
    else:
        MODEL = train_dummy_model()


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
