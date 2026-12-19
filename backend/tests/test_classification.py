from pathlib import Path

import pytest

from app.services.classification_service import PredictionResult, SklearnClassifieur


def test_sklearn_classifier_uses_environment_model_path(monkeypatch, tmp_path: Path) -> None:
    model_path = tmp_path / "custom.joblib"
    monkeypatch.setenv("CLASSIFIER_MODEL_PATH", str(model_path))

    classifier = SklearnClassifieur()

    assert classifier.model_path == model_path


def test_model_is_loaded_lazily_and_only_once(monkeypatch, tmp_path: Path) -> None:
    model_path = tmp_path / "classifier.joblib"
    model_path.write_bytes(b"fake model")
    model_path.with_name("metadata.json").write_text('{"version": "test-v1"}', encoding="utf-8")
    loads = []

    class Classifier:
        classes_ = ["C2", "C1"]

    class Model:
        named_steps = {"classifier": Classifier()}

        def predict_proba(self, texts):
            import numpy as np

            return np.array([[0.2, 0.8]])

    from ml.src.predict import _load_model, _load_model_version

    monkeypatch.setattr(
        "ml.src.predict.joblib.load", lambda path: loads.append(str(path)) or Model()
    )
    _load_model.cache_clear()
    _load_model_version.cache_clear()

    classifier = SklearnClassifieur(model_path)

    assert loads == []
    assert classifier.predict("Test de remboursement") == PredictionResult("C1", 0.8, "test-v1")
    assert classifier.predict("Autre texte") == PredictionResult("C1", 0.8, "test-v1")
    assert loads == [str(model_path.resolve())]

    _load_model.cache_clear()
    _load_model_version.cache_clear()


def test_missing_model_is_reported_as_optional_classifier_failure(tmp_path: Path) -> None:
    from app.services.classification_service import ClassifierUnavailable

    classifier = SklearnClassifieur(tmp_path / "missing.joblib")

    with pytest.raises(ClassifierUnavailable):
        classifier.predict("Texte de test")
