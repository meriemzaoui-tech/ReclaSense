"""Module de prétraitement des textes pour le modèle de classification.

Ce fichier sert de point d'entrée pour les étapes de nettoyage, normalisation et
vectorisation du texte avant entrainement ou inférence.
"""

from __future__ import annotations


def normalize_text(text: str) -> str:
    """Nettoie et normalise un texte avant apprentissage."""
    if not isinstance(text, str):
        raise TypeError("Le texte doit être une chaîne de caractères.")
    return " ".join(text.strip().split())


def build_features(texts: list[str]) -> list[str]:
    """Prépare la liste des textes pour le pipeline de modélisation."""
    return [normalize_text(text) for text in texts]
