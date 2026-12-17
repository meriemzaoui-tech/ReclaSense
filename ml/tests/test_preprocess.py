import pytest

from ml.src.preprocess import normalize_text


def test_normalize_text_standardizes_arabic_and_latin_text() -> None:
    assert normalize_text("  ÉTÉ  أَإِآٱـ۱۲۳ ١٢٣  ") == "été اااا123 123"


def test_normalize_text_rejects_non_strings() -> None:
    with pytest.raises(TypeError, match="chaîne de caractères"):
        normalize_text(None)  # type: ignore[arg-type]
