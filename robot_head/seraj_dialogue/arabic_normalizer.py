import re

_DIACRITICS = re.compile(r"[\u0610-\u061a\u064b-\u065f\u0670\u06d6-\u06ed]")
_WHITESPACE = re.compile(r"\s+")


def normalize_arabic(text: str, normalize_alif_maqsura: bool = True) -> str:
    value = _DIACRITICS.sub("", str(text or ""))
    value = value.replace("\u0640", "")
    value = value.translate(str.maketrans({"أ": "ا", "إ": "ا", "آ": "ا"}))
    if normalize_alif_maqsura:
        value = value.replace("ى", "ي")
    return _WHITESPACE.sub(" ", value).strip()


class ArabicNormalizer:
    def normalize(self, text: str) -> tuple[str, str]:
        original = str(text or "").strip()
        return original, normalize_arabic(original)

