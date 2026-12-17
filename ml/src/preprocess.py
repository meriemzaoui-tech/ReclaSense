"""Module de prétraitement des textes pour le modèle de classification.

Ce fichier sert de point d'entrée pour les étapes de nettoyage, normalisation et
vectorisation du texte avant entrainement ou inférence.
"""

from __future__ import annotations

import unicodedata


_ARABIC_ALIFS = str.maketrans(
    {
        "\u0622": "\u0627",
        "\u0623": "\u0627",
        "\u0625": "\u0627",
        "\u0671": "\u0627",
    }
)
_ARABIC_DIGITS = str.maketrans(
    "٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹",
    "01234567890123456789",
)


def normalize_text(text: str) -> str:
    """Nettoie et normalise un texte avant apprentissage."""
    if not isinstance(text, str):
        raise TypeError("Le texte doit être une chaîne de caractères.")
    normalized = text.lower().translate(_ARABIC_ALIFS)
    normalized = "".join(
        character
        for character in normalized
        if character != "\u0640"
        and not (
            unicodedata.category(character) == "Mn"
            and "\u0600" <= character <= "\u08ff"
        )
    )
    return " ".join(normalized.split()).translate(_ARABIC_DIGITS)


def build_features(texts: list[str]) -> list[str]:
    """Prépare la liste des textes pour le pipeline de modélisation."""
    return [normalize_text(text) for text in texts]
