import os

import numpy as np

from src.terra_genesis.model import build_model


def main():
    # Dummy dataset (features: moisture, pH, organic_matter)
    X_train = np.array([[0.3, 6.5, 4.2], [0.45, 7.0, 3.9], [0.4, 6.8, 4.5]], dtype=float)
    y_train = np.array([0.7, 0.85, 0.8], dtype=float)  # Soil health score (0-1)

    model = build_model()
    model.fit(X_train, y_train, epochs=int(os.getenv("EPOCHS", 50)), verbose=1)

    os.makedirs("models", exist_ok=True)
    # Save Keras model if available; otherwise save a lightweight fallback
    if hasattr(model, "save"):
        model.save("models/model.keras")
        print("Saved model to models/model.keras")
    else:
        # Fallback: persist learned weights for the SimpleModel
        weights = getattr(model, "weights_", None)
        if weights is not None:
            import numpy as _np

            _np.savez("models/model_fallback_weights.npz", weights=weights)
            print("Saved fallback model weights to models/model_fallback_weights.npz")
        else:
            print("No weights to save for fallback model.")


if __name__ == "__main__":
    main()
