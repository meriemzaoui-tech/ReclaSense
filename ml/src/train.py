"""Entraînement et sélection des modèles de classification de référence."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import joblib
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
    precision_recall_fscore_support,
)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline

from ml.src.preprocess import normalize_text


ML_DIR = Path(__file__).resolve().parents[1]
CORPUS_PATH = ML_DIR / "data" / "raw" / "corpus_pilote.csv"
MODEL_PATH = ML_DIR / "models" / "classifier.joblib"
METADATA_PATH = ML_DIR / "models" / "metadata.json"
RANDOM_STATE = 42
TEST_SIZE = 0.3
MODEL_VERSION = "1.0.0"
REQUIRED_COLUMNS = {"id", "texte", "categorie", "langue"}


def load_corpus(corpus_path: Path = CORPUS_PATH) -> pd.DataFrame:
    """Charge et valide le corpus pilote."""
    data = pd.read_csv(corpus_path, encoding="utf-8-sig")
    missing_columns = REQUIRED_COLUMNS.difference(data.columns)
    if missing_columns:
        raise ValueError(f"Colonnes manquantes dans le corpus : {sorted(missing_columns)}")
    if data.empty:
        raise ValueError("Le corpus est vide.")

    for column in ("texte", "categorie", "langue"):
        if data[column].isna().any():
            raise ValueError(f"Le corpus contient des valeurs vides dans « {column} ».")
    if (data["texte"].astype(str).str.strip() == "").any():
        raise ValueError("Le corpus contient des textes vides.")

    data["texte"] = data["texte"].map(normalize_text)
    data["categorie"] = data["categorie"].astype(str)
    data["langue"] = data["langue"].astype(str)
    return data


def split_corpus(data: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Produit un split reproductible stratifié par catégorie et langue."""
    strata = data["categorie"] + "|" + data["langue"]
    counts = strata.value_counts()
    if (counts < 2).any():
        raise ValueError(
            "Chaque combinaison catégorie/langue doit contenir au moins "
            "deux exemples pour une séparation stratifiée."
        )
    try:
        train_data, test_data = train_test_split(
            data,
            test_size=TEST_SIZE,
            random_state=RANDOM_STATE,
            stratify=strata,
        )
    except ValueError as error:
        raise ValueError(
            "Le corpus ne permet pas une séparation stratifiée 70/30 "
            "par catégorie et langue."
        ) from error
    return train_data, test_data


def _build_pipeline(analyzer: str, ngram_range: tuple[int, int]) -> Pipeline:
    vectorizer = TfidfVectorizer(
        analyzer=analyzer,
        ngram_range=ngram_range,
        lowercase=False,
        preprocessor=normalize_text,
    )
    return Pipeline(
        [
            ("tfidf", vectorizer),
            ("classifier", LogisticRegression(max_iter=1000, random_state=RANDOM_STATE)),
        ]
    )


def _metric_details(
    y_true: list[str], y_pred: list[str], labels: list[str]
) -> dict[str, Any]:
    precision, recall, _, _ = precision_recall_fscore_support(
        y_true, y_pred, labels=labels, zero_division=0
    )
    return {
        "accuracy": float(accuracy_score(y_true, y_pred)),
        "precision_par_classe": {
            label: float(value) for label, value in zip(labels, precision)
        },
        "rappel_par_classe": {
            label: float(value) for label, value in zip(labels, recall)
        },
        "f1_macro": float(f1_score(y_true, y_pred, labels=labels, average="macro")),
        "matrice_confusion": confusion_matrix(y_true, y_pred, labels=labels).tolist(),
    }


def evaluate_predictions(
    model: Pipeline, test_data: pd.DataFrame
) -> tuple[dict[str, Any], list[str], list[str]]:
    """Calcule les métriques globales, par langue et le coût moyen d'inférence."""
    texts = test_data["texte"].tolist()
    y_true = test_data["categorie"].tolist()
    labels = sorted(test_data["categorie"].unique().tolist())

    from time import perf_counter

    started_at = perf_counter()
    probabilities = [model.predict_proba([text])[0] for text in texts]
    inference_seconds = perf_counter() - started_at
    classes = model.named_steps["classifier"].classes_
    y_pred = [str(classes[int(probability.argmax())]) for probability in probabilities]

    metrics = _metric_details(y_true, y_pred, labels)
    metrics["par_langue"] = {}
    for language in sorted(test_data["langue"].unique()):
        indices = [index for index, value in enumerate(test_data["langue"]) if value == language]
        language_labels = sorted(
            test_data.iloc[indices]["categorie"].unique().tolist()
        )
        language_metrics = _metric_details(
            [y_true[index] for index in indices],
            [y_pred[index] for index in indices],
            language_labels,
        )
        metrics["par_langue"][str(language)] = {
            "accuracy": language_metrics["accuracy"],
            "f1_macro": language_metrics["f1_macro"],
        }
    metrics["temps_inference_moyen_ms"] = (
        inference_seconds * 1000 / len(texts) if texts else 0.0
    )
    return metrics, y_true, y_pred


def train_model(corpus_path: Path = CORPUS_PATH) -> str:
    """Compare les pipelines et sauvegarde le modèle au meilleur F1 macro."""
    data = load_corpus(corpus_path)
    train_data, test_data = split_corpus(data)
    candidates = (
        ("word", (1, 2), "mots"),
        ("char_wb", (2, 5), "caractères char_wb"),
    )

    best_model: Pipeline | None = None
    best_metrics: dict[str, Any] | None = None
    best_vectorization: dict[str, Any] | None = None
    for analyzer, ngram_range, label in candidates:
        model = _build_pipeline(analyzer, ngram_range)
        model.fit(train_data["texte"], train_data["categorie"])
        metrics, _, _ = evaluate_predictions(model, test_data)
        if best_metrics is None or metrics["f1_macro"] > best_metrics["f1_macro"]:
            best_model = model
            best_metrics = metrics
            best_vectorization = {
                "type": "TF-IDF",
                "analyseur": analyzer,
                "description": label,
                "ngram_range": list(ngram_range),
            }

    if best_model is None or best_metrics is None or best_vectorization is None:
        raise RuntimeError("Aucun pipeline de classification n'a pu être entraîné.")

    MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(best_model, MODEL_PATH)
    metadata = {
        "version": MODEL_VERSION,
        "date": datetime.now(timezone.utc).isoformat(),
        "vectorisation": best_vectorization,
        "metriques": best_metrics,
        "separation": {
            "entrainement": 0.7,
            "test": 0.3,
            "graine": RANDOM_STATE,
            "stratification": ["categorie", "langue"],
        },
    }
    METADATA_PATH.write_text(
        json.dumps(metadata, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return str(MODEL_PATH)


if __name__ == "__main__":
    print(train_model())
