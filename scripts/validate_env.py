import os
import sys
from typing import List, Tuple

REQUIRED_VARS: List[str] = [
    # GCP/Earth Engine
    "GOOGLE_APPLICATION_CREDENTIALS",
    "GCP_PROJECT",
    # Database
    "DB_NAME",
    "DB_USER",
    "DB_PASSWORD",
    "DB_HOST",
    "DB_PORT",
    # Sentinel Hub (optional but useful)
    "SH_INSTANCE_ID",
    "SH_CLIENT_ID",
    "SH_CLIENT_SECRET",
    # MQTT (optional)
    "MQTT_BROKER",
    "MQTT_PORT",
    "MQTT_TOPIC",
]

OPTIONAL_MODEL_VARS: List[str] = [
    "MODEL_PATH",
    "MODEL_GCS_BUCKET",
    "MODEL_GCS_BLOB",
]


def check_env() -> int:
    missing: List[str] = []
    notes: List[Tuple[str, str]] = []

    for var in REQUIRED_VARS:
        val = os.getenv(var)
        if not val:
            missing.append(var)
        else:
            if var == "GOOGLE_APPLICATION_CREDENTIALS":
                if not os.path.exists(val):
                    notes.append((var, f"Path does not exist: {val}"))
            if var == "DB_PORT":
                try:
                    int(val)
                except Exception:
                    notes.append((var, f"Not an integer: {val}"))
            if var == "MQTT_PORT":
                try:
                    int(val)
                except Exception:
                    notes.append((var, f"Not an integer: {val}"))

    for var in OPTIONAL_MODEL_VARS:
        val = os.getenv(var)
        if val:
            if var == "MODEL_PATH" and os.path.dirname(val):
                os.makedirs(os.path.dirname(val), exist_ok=True)

    if missing:
        print("Missing required environment variables:")
        for m in missing:
            print(f"- {m}")
    else:
        print("All required environment variables are set.")

    if notes:
        print("\nNotes:")
        for k, v in notes:
            print(f"- {k}: {v}")

    # Non-zero exit if anything missing
    return 1 if missing else 0


if __name__ == "__main__":
    sys.exit(check_env())
