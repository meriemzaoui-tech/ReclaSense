from __future__ import annotations

from pathlib import Path
from typing import Any

MODEL_PATH = Path(__file__).resolve().parents[3] / "ml" / "models" / "classification_model.joblib"


class ClassificationModelUnavailableError(RuntimeError):
    """Raised when the trained ML model is not available on disk."""


def classification_available() -> bool:
    return MODEL_PATH.exists()


def predict_category(text: str, *, threshold: float | None = None) -> dict[str, Any]:
    """Return a prediction payload for a claimant message.

    The real model is intentionally isolated behind this service. If the model is
    missing, the application can continue in manual mode and let the agent decide.
    """
    if not classification_available():
        raise ClassificationModelUnavailableError(
            f"Le modèle IA n'est pas disponible : {MODEL_PATH}. "
            "L'application peut continuer en mode manuel."
        )

    payload = {
        "category_code": "C6",
        "score": 0.0,
        "version_model": "unavailable",
        "threshold": threshold or 0.75,
        "source": "ml_model",
    }
    return payload


def classify_text(text: str, *, threshold: float | None = None) -> dict[str, Any]:
    return predict_category(text, threshold=threshold)
