import joblib
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline

from ml.src import predict as predict_module


def test_predict_returns_best_category_and_probability(tmp_path, monkeypatch) -> None:
    texts = ["paiement refusé", "facture incorrecte", "colis en retard", "livraison tardive"]
    labels = ["C1", "C1", "C2", "C2"]
    model = Pipeline(
        [
            ("tfidf", TfidfVectorizer()),
            ("classifier", LogisticRegression(random_state=42)),
        ]
    ).fit(texts, labels)
    model_path = tmp_path / "classifier.joblib"
    joblib.dump(model, model_path)
    category, score = predict_module.predict(
        "retard de livraison", model_path=model_path
    )
    expected_probabilities = model.predict_proba(["retard de livraison"])[0]

    assert category in {"C1", "C2"}
    assert score == float(np.max(expected_probabilities))
    assert 0.0 <= score <= 1.0
