"""Lazy inference for the serialized claim classifier."""

from __future__ import annotations

import json
import os
from functools import lru_cache
from pathlib import Path

import joblib

from ml.src.train import MODEL_PATH as DEFAULT_MODEL_PATH
from ml.src.preprocess import normalize_text


def _resolve_model_path(model_path: str | Path | None = None) -> Path:
    configured = model_path or os.getenv("CLASSIFIER_MODEL_PATH") or DEFAULT_MODEL_PATH
    return Path(configured).expanduser().resolve()


@lru_cache(maxsize=4)
def _load_model(model_path: str):
    path = Path(model_path)
    if not path.is_file():
        raise FileNotFoundError(f"Model not found : {path}")
    return joblib.load(path)


@lru_cache(maxsize=4)
def _load_model_version(model_path: str) -> str:
    metadata_path = Path(model_path).with_name("metadata.json")
    metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
    return str(metadata["version"])


def get_model_version(model_path: str | Path | None = None) -> str:
    """Lit et met en cache la version stored dans metadata.json."""
    return _load_model_version(str(_resolve_model_path(model_path)))


def predict(texte: str, *, model_path: str | Path | None = None) -> tuple[str, float]:
    """Return the predicted category code and probability."""
    resolved_path = str(_resolve_model_path(model_path))
    model = _load_model(resolved_path)
    probabilities = model.predict_proba([normalize_text(texte)])[0]
    classes = model.named_steps["classifier"].classes_
    best_index = int(probabilities.argmax())
    return str(classes[best_index]), float(probabilities[best_index])


def predict_label(text: str) -> dict[str, float | str]:
    """Compatibility with the module legacy interface."""
    label, score = predict(text)
    return {"label": label, "score": score}
