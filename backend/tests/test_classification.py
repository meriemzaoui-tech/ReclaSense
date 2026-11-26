import pytest

from app.services.classification_service import (
    ClassificationModelUnavailableError,
    predict_category,
)


def test_prediction_fails_cleanly_when_model_is_missing() -> None:
    with pytest.raises(ClassificationModelUnavailableError):
        predict_category("Je veux un remboursement pour une commande livrée en retard")
