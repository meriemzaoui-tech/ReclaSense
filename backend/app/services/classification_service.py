from __future__ import annotations

import os
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Protocol


SOURCE_PATH = Path(__file__).resolve()
PROJECT_ROOT = SOURCE_PATH.parents[3]
if not (PROJECT_ROOT / "ml").is_dir():
    PROJECT_ROOT = SOURCE_PATH.parents[2]
DEFAULT_MODEL_PATH = PROJECT_ROOT / "ml" / "models" / "classifier.joblib"
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


@dataclass(frozen=True)
class PredictionResult:
    category_code: str
    score: float
    version: str


class Classifieur(Protocol):
    def predict(self, text: str) -> PredictionResult: ...


class SklearnClassifieur:
    """Classifieur sklearn chargé à la première prédiction et conservé en mémoire."""

    def __init__(self, model_path: str | Path | None = None) -> None:
        configured_path = model_path or os.getenv("CLASSIFIER_MODEL_PATH") or DEFAULT_MODEL_PATH
        self.model_path = Path(configured_path).expanduser()

    def predict(self, text: str) -> PredictionResult:
        try:
            from ml.src.predict import get_model_version, predict

            category_code, score = predict(text, model_path=self.model_path)
            return PredictionResult(
                category_code=category_code,
                score=score,
                version=get_model_version(self.model_path),
            )
        except Exception as exc:
            raise ClassifierUnavailable("Le modèle de classification est indisponible.") from exc


class ClassifierUnavailable(RuntimeError):
    """Raised when the optional ML model cannot produce a prediction."""

_default_classifier: Classifieur | None = None


def get_classifieur() -> Classifieur:
    global _default_classifier
    if _default_classifier is None:
        _default_classifier = SklearnClassifieur()
    return _default_classifier
