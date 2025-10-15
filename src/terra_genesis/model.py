from __future__ import annotations

import os
from typing import Any, List

import numpy as np

# Try to import TensorFlow; fall back to a lightweight numpy model for environments
# where TF wheels are unavailable (e.g., newer Python versions).
try:  # pragma: no cover - import-time capability detection
    import tensorflow as tf  # type: ignore
    from tensorflow.keras.layers import Dense  # type: ignore
    from tensorflow.keras.models import Sequential  # type: ignore

    TF_AVAILABLE = True
except Exception:  # pragma: no cover
    tf = None  # type: ignore
    Sequential = Any  # type: ignore
    Dense = Any  # type: ignore
    TF_AVAILABLE = False


DEFAULT_INPUT_DIM = 3  # moisture, pH, organic_matter


class SimpleModel:
    """Very small stand-in for Keras when TF is unavailable.

    Implements .fit(X, y) and .predict(X) with a trivial linear model fitted by least squares.
    """

    def __init__(self, input_dim: int = DEFAULT_INPUT_DIM) -> None:
        self.input_dim = input_dim
        self.weights_: np.ndarray | None = None

    def fit(
        self,
        X: np.ndarray,
        y: np.ndarray,
        epochs: int = 1,
        verbose: int = 0,
        **_: Any,
    ) -> None:
        X = np.asarray(X, dtype=np.float32)
        y = np.asarray(y, dtype=np.float32).reshape(-1, 1)
        # Add bias term
        Xb = np.concatenate([X, np.ones((X.shape[0], 1), dtype=np.float32)], axis=1)
        # Closed-form least squares: w = (X^T X)^(-1) X^T y
        try:
            w = np.linalg.pinv(Xb.T @ Xb) @ Xb.T @ y
        except Exception:
            w = np.zeros((Xb.shape[1], 1), dtype=np.float32)
        self.weights_ = w

    def predict(self, X: np.ndarray, verbose: int = 0, **_: Any) -> np.ndarray:
        X = np.asarray(X, dtype=np.float32)
        Xb = np.concatenate([X, np.ones((X.shape[0], 1), dtype=np.float32)], axis=1)
        if self.weights_ is None:
            return np.zeros((X.shape[0], 1), dtype=np.float32)
        y = Xb @ self.weights_
        # squash to [0,1]
        return 1 / (1 + np.exp(-y))


def build_model(input_dim: int = DEFAULT_INPUT_DIM) -> Any:
    if TF_AVAILABLE:
        model = Sequential(
            [
                Dense(16, activation="relu", input_shape=(input_dim,)),
                Dense(8, activation="relu"),
                Dense(1, activation="sigmoid"),
            ]
        )
        model.compile(optimizer="adam", loss="mse")
        return model
    else:  # fallback
        return SimpleModel(input_dim=input_dim)


def train_dummy_model() -> Any:
    X_train = np.array([[0.3, 6.5, 4.2], [0.45, 7.0, 3.9], [0.4, 6.8, 4.5]], dtype=np.float32)
    y_train = np.array([0.7, 0.85, 0.8], dtype=np.float32)

    model = build_model()
    # Epochs are ignored by SimpleModel but included for API compatibility
    model.fit(X_train, y_train, epochs=int(os.getenv("EPOCHS", 50)), verbose=0)
    return model


def load_simple_model_from_weights(path: str, input_dim: int = DEFAULT_INPUT_DIM) -> SimpleModel:
    """Load a SimpleModel from a saved weights .npz file.

    The file is expected to contain an array under key "weights" with shape
    (input_dim + 1, 1) representing the linear weights including bias.
    """
    data = np.load(path)
    weights = data.get("weights")
    sm = SimpleModel(input_dim=input_dim)
    if weights is None:
        # initialize zero weights if file format is unexpected
        sm.weights_ = np.zeros((input_dim + 1, 1), dtype=np.float32)
    else:
        sm.weights_ = np.asarray(weights, dtype=np.float32)
    return sm


def predict_soil_health(model: Any, features: List[float]) -> float:
    arr = np.array([features], dtype=np.float32)
    pred = model.predict(arr, verbose=0)
    return float(pred[0][0])
