"""Évaluation du modèle sauvegardé et génération d'un rapport texte."""

from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import joblib
from sklearn.metrics import classification_report

from ml.src.train import (
    MODEL_PATH,
    ML_DIR,
    evaluate_predictions,
    load_corpus,
    split_corpus,
)

REPORT_DIR = ML_DIR / "reports"


def evaluate_model(
    model_path: Path = MODEL_PATH, corpus_path: Path | None = None
) -> dict[str, Any]:
    """Évalue le modèle sur le split de test reproductible et écrit un rapport."""
    if not model_path.is_file():
        raise FileNotFoundError(f"Modèle introuvable : {model_path}")
    model = joblib.load(model_path)
    data = load_corpus(corpus_path) if corpus_path is not None else load_corpus()
    _, test_data = split_corpus(data)
    metrics, y_true, y_pred = evaluate_predictions(model, test_data)

    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    report_path = REPORT_DIR / "evaluation_report.txt"
    class_report = classification_report(y_true, y_pred, zero_division=0)
    lines = [
        "Rapport d'évaluation du classifieur de réclamations",
        f"Date UTC : {datetime.now(timezone.utc).isoformat()}",
        "",
        f"Accuracy : {metrics['accuracy']:.4f}",
        f"F1 macro : {metrics['f1_macro']:.4f}",
        f"Temps d'inférence moyen : {metrics['temps_inference_moyen_ms']:.4f} ms/texte",
        "",
        "Précision et rappel par classe :",
        class_report,
        "Matrice de confusion (ordre des classes trié) :",
        str(metrics["matrice_confusion"]),
        "",
        "Résultats par langue :",
    ]
    for language, language_metrics in metrics["par_langue"].items():
        lines.append(
            f"- {language} : accuracy={language_metrics['accuracy']:.4f}, "
            f"F1 macro={language_metrics['f1_macro']:.4f}"
        )
    report_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    metrics["rapport"] = str(report_path)
    return metrics


if __name__ == "__main__":
    print(evaluate_model())
